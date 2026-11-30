#include "midi_uart.h"

#include <algorithm>
#include <cinttypes>

#include "esphome/core/hal.h"
#include "esphome/core/log.h"

namespace esphome::midi_uart {

static const char *const TAG = "midi.uart";

// 31250 baud is 3125 bytes/s, about 50 bytes per 16 ms loop. Reading at most max_bytes_per_loop_ bytes per loop
// in fixed stack chunks keeps a burst (e.g. a large SysEx dump) from holding up other components without dynamic
// allocation; the UART buffer keeps the rest for the next loop.
static constexpr size_t READ_CHUNK = 32;

void MidiUartPort::setup() {
  this->setup_midi_port_();
  if (this->connection_timeout_ms_ > 0) {
    this->add_on_message_callback([this](const midi::MidiMessage &) {
      this->last_rx_ms_ = millis();
      this->set_connected_(true);
    });
  }
}

void MidiUartPort::loop() {
  if (this->connection_timeout_ms_ == 0) {
    if (!this->startup_connected_) {
      this->startup_connected_ = true;
      this->set_connected_(true);
    }
    if (!this->rx_enabled_) {
      this->disable_loop();
      return;
    }
  }
  if (this->rx_enabled_) {
    uint8_t buffer[READ_CHUNK];
    size_t budget = this->max_bytes_per_loop_;
    while (budget > 0) {
      const size_t available = this->available();
      if (available == 0)
        break;
      const size_t count = std::min({available, budget, READ_CHUNK});
      if (!this->read_array(buffer, count))
        break;
      this->receive_bytes_(buffer, count);
      budget -= count;
    }
  }
  if (this->connection_timeout_ms_ > 0 && this->is_connected() &&
      (millis() - this->last_rx_ms_) >= this->connection_timeout_ms_) {
    this->set_connected_(false);
  }
}

void MidiUartPort::send_message_(const midi::MidiMessage &msg) {
  if (!this->tx_enabled_)
    return;
  if (msg.is_sysex()) {
    // Written straight from the view; the encoder only needs to know running status is cleared.
    this->encoder_.note_sent(msg);
    this->write_array(msg.sysex_data, msg.sysex_length);
    return;
  }
  uint8_t buffer[midi::MIDI_MAX_SHORT_MESSAGE_LENGTH];
  const size_t length = this->encoder_.encode(msg, buffer, sizeof(buffer));
  if (length != 0)
    this->write_array(buffer, length);
}

void MidiUartPort::dump_config() {
  ESP_LOGCONFIG(TAG, "MIDI UART port:");
  this->dump_midi_port_config_(TAG);
  ESP_LOGCONFIG(TAG,
                "  Running status: %s\n"
                "  Max bytes per loop: %u",
                YESNO(this->encoder_.get_running_status()), static_cast<unsigned>(this->max_bytes_per_loop_));
  if (this->connection_timeout_ms_ > 0) {
    ESP_LOGCONFIG(TAG, "  Connection timeout: %" PRIu32 " ms", this->connection_timeout_ms_);
  }
}

}  // namespace esphome::midi_uart
