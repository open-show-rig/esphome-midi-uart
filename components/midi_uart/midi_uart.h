#pragma once

#include <cstdint>

#include "esphome/components/midi/midi_encoder.h"
#include "esphome/components/midi/midi_message.h"
#include "esphome/components/midi/midi_port.h"
#include "esphome/components/uart/uart.h"
#include "esphome/core/component.h"

namespace esphome::midi_uart {

static constexpr uint16_t DEFAULT_MAX_BYTES_PER_LOOP = 128;

/// DIN / TRS MIDI on an ESPHome UART bus (31250 baud, 8N1).
class MidiUartPort : public Component, public uart::UARTDevice, public midi::MidiPort {
 public:
  void setup() override;
  void loop() override;
  void dump_config() override;

  /// Leave out repeated status bytes when sending.
  void set_running_status(bool enabled) { this->encoder_.set_running_status(enabled); }
  /// Maximum number of received UART bytes drained per loop() iteration.
  void set_max_bytes_per_loop(uint16_t max_bytes) { this->max_bytes_per_loop_ = max_bytes; }
  uint16_t get_max_bytes_per_loop() const { return this->max_bytes_per_loop_; }

 protected:
  void send_message_(const midi::MidiMessage &msg) override;

  midi::MidiStreamEncoder encoder_;
  uint16_t max_bytes_per_loop_{DEFAULT_MAX_BYTES_PER_LOOP};
};

}  // namespace esphome::midi_uart
