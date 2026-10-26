#pragma once

#include "esphome/components/midi/midi_encoder.h"
#include "esphome/components/midi/midi_message.h"
#include "esphome/components/midi/midi_port.h"
#include "esphome/components/uart/uart.h"
#include "esphome/core/component.h"

namespace esphome::midi_uart {

/// DIN / TRS MIDI on an ESPHome UART bus (31250 baud, 8N1).
class MidiUartPort : public Component, public uart::UARTDevice, public midi::MidiPort {
 public:
  void setup() override;
  void loop() override;
  void dump_config() override;

  /// Leave out repeated status bytes when sending.
  void set_running_status(bool enabled) { this->encoder_.set_running_status(enabled); }
  /// Set from codegen when the UART has no rx_pin / tx_pin.
  void set_rx_enabled(bool enabled) { this->rx_enabled_ = enabled; }
  void set_tx_enabled(bool enabled) { this->tx_enabled_ = enabled; }

 protected:
  void send_message_(const midi::MidiMessage &msg) override;

  midi::MidiStreamEncoder encoder_;
  bool rx_enabled_{true};
  bool tx_enabled_{true};
};

}  // namespace esphome::midi_uart
