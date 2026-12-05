# ESPHome MIDI over UART (`midi_uart`)

An [ESPHome](https://esphome.io) external component for classic 5-pin DIN (or TRS) MIDI, using an ESPHome
[`uart`](https://esphome.io/components/uart/) bus at 31250 baud. It is a transport for the
[`midi`](https://github.com/open-show-rig/esphome-midi) base component: every `midi_uart` port has all the options,
triggers, actions, and conditions of a MIDI port, and can route to and from any other MIDI port (virtual, USB, BLE, …).

## Features

- MIDI in, MIDI out, or both, on any UART that ESPHome supports (ESP32 with ESP-IDF or Arduino, ESP8266,
  RP2040, LibreTiny).
- Several ports at once, with routing between them and to other port types.
- Optional running status when sending.
- No Arduino MIDI library, no memory allocation while receiving or sending.

## Requirements / Compatibility

- **ESPHome:** Developed and tested against ESPHome 2026.11.0 (and expected to work on newer releases).
  Older versions are untested, but reports of success (or failure) with them are welcome!
- **Hardware-tested:** ESP32-S3 with ESP-IDF — LilyGO T-Embed with DIN MIDI IN/OUT
- **Compile-tested (no hardware):** ESP32 (ESP-IDF and Arduino), ESP8266 (Arduino), RP2040 (Arduino),
  and BK72xx (LibreTiny). Should work on any target supported by ESPHome's `uart` component (such as
  RTL87xx / LN882x), except host (doesn't support 31250 baud) and nRF52 (no ESPHome `uart` support yet).
- **Home Assistant:** Not required. Works fully standalone or alongside Home Assistant.

## MIDI Connector Hardware

Unlike most other transports provided by this [project](https://github.com/open-show-rig), a typical
ESP32 or similar board does not have all of the required hardware for UART MIDI connections, such as
via 5-pin DIN or TRS jacks.

A connector breakout board alone is not necessarily a suitable MIDI interface. Prefer modules with
documented schematics or specifications confirming that it provides **proper electrical isolation
and signal conditioning**, rather than simply exposing the connector pins. For reliable operation
with an ESP32 or similar microcontroller:

- **Opto-isolation on MIDI IN:** MIDI IN should use an optocoupler to electrically isolate the
  receiving device and protect the microcontroller from ground loops and electrical faults.
- **Proper output circuitry:** MIDI OUT should include the appropriate current-limiting resistors
  and output circuitry to meet the MIDI electrical specifications.
- **3.3V logic compatibility:** For an ESP32-based board, the module should operate with 3.3V UART
  signals, without requiring 5V logic or exposing ESP32 GPIO pins to 5V. Other boards or
  microcontrollers may require 5V logic, instead. Some products support both, via a jumper.
- **UART compatibility:** The module should connect directly to standard UART TX/RX signals, without
  requiring additional level shifters or signal conditioning.
- **Correct connector implementation:** For TRS MIDI, verify the module uses the appropriate Type A
  or Type B wiring, as required by your equipment.

### Tested Products

The maintainer has had success on real hardware with both of the "Badass" products, below, either
directly connected to the ESP32's UART pins or via an I2C UART multiplexer. Have you used something
else?  Feel free to provide information on other hardware
[here](https://github.com/open-show-rig/esphome-midi-uart/issues/1).

- [Badass MIDI CHIP Pro](https://www.roxxxtar.com/badassmidi-midi-chip-pro) for 5-pin DIN
- [Badass MC Pro Micro](https://www.roxxxtar.com/badassmidi-midi-chip-pro-micro) for TRS Type A

## Installation

Both repositories are needed: this one and the `midi` base.

```yaml
external_components:
  - source: github://open-show-rig/esphome-midi
    components: [midi]
  - source: github://open-show-rig/esphome-midi-uart
    components: [midi_uart]
```

## Minimal configuration

```yaml
uart:
  - id: uart_midi
    rx_pin: GPIO16
    tx_pin: GPIO17
    baud_rate: 31250

midi_uart:
  - id: din
    uart_id: uart_midi
    on_note_on:
      - then:
          - logger.log:
              format: "Note on: channel %u note %u velocity %u"
              args: [channel, note, velocity]
```

No `midi:` block is needed; add one only if you want a virtual port.

## Configuration variables

- **id** (*Optional*, ID): The port ID, used by actions, conditions and `thru`.
- **uart_id** (*Optional*, ID): The `uart` bus. Required when there is more than one. The bus must use
  `baud_rate: 31250` with the default 8 data bits, no parity and 1 stop bit (checked when validating the config).
  It may have only an `rx_pin` (MIDI in only) or only a `tx_pin` (MIDI out only).
- **running_status** (*Optional*, boolean): When sending, leave out the status byte of a channel message that has
  the same status as the one before. Saves bandwidth; some old receivers mishandle it. Default `false`.
- **max_bytes_per_loop** (*Optional*, int, 1–8192): Maximum number of received UART bytes drained per main `loop()`
  pass. Bytes are read in fixed 32-byte stack chunks so increasing this uses no extra RAM. Default `128`.
- **connection_timeout** (*Optional*, [Time](https://esphome.io/guides/configuration-types/#time)): Optional RX
  idle timeout for `midi.is_connected`, `on_connect`, and `on_disconnect` (for example `500ms` with a peer that
  sends MIDI Active Sensing every 300 ms). When omitted, the port becomes connected once startup completes and
  remains connected. When set, the port starts disconnected, connects on any received MIDI message (including
  Active Sensing), and disconnects if no message arrives within the timeout.

Plus the options shared by every MIDI port (see the [`midi` README](https://github.com/open-show-rig/esphome-midi/blob/main/README.md)):

- **direction** (*Optional*, string): `input`, `output`, or `both`. When omitted, direction is auto-detected from
  the `uart` bus's `rx_pin` / `tx_pin`. When specified, config validation requires the matching `rx_pin` and/or
  `tx_pin` on the `uart` bus (and allows restricting a two-pin UART to `input` or `output` only).
- **thru** (*Optional*, list of port IDs): Ports every received message is sent out of. Listing this port's own
  ID enables soft-thru (daisy-chaining MIDI IN to MIDI OUT) without a validation warning.
- **allow_thru_echo** (*Optional*, boolean): Allow messages originating on this port to be forwarded back out of
  it through an intermediate loopback bus. Default `false`.
- **sysex_max_length** (*Optional*, int, 4–8192): Largest SysEx message kept, including `F0`/`F7`. Default `128`.
- **note_on_velocity_zero_as_note_off** (*Optional*, boolean): Default `true`.

## Triggers, actions and conditions

All triggers (`on_connect`, `on_disconnect`, `on_message`, `on_note_on`, `on_note_off`, `on_control_change`,
`on_program_change`, `on_pitch_bend`, `on_channel_pressure`, `on_poly_pressure`, `on_sysex`, `on_realtime`),
actions (`midi.send`, `midi.send_note_on`, `midi.send_note_off`, `midi.send_control_change`,
`midi.send_program_change`, `midi.send_pitch_bend`, `midi.send_channel_pressure`, `midi.send_poly_pressure`,
`midi.send_sysex`, `midi.send_realtime`, `midi.send_raw`, `midi.inject`), and the `midi.is_connected`
condition from the
[`midi` component](https://github.com/open-show-rig/esphome-midi/blob/main/README.md) work on `midi_uart` ports.
Without `connection_timeout`, a UART port becomes connected once startup completes and stays connected; with
`connection_timeout`, connection state tracks incoming MIDI activity.
See [`esphome-midi/EXAMPLES.md`](https://github.com/open-show-rig/esphome-midi/blob/main/EXAMPLES.md) for filtering-thru, remapping, and routing
patterns.

## Examples

### MIDI thru box with a merge point

```yaml
uart:
  - id: uart_1
    rx_pin: GPIO16
    tx_pin: GPIO17
    baud_rate: 31250
  - id: uart_2
    rx_pin: GPIO18
    tx_pin: GPIO19
    baud_rate: 31250

midi:
  - id: midi_bus           # one place for automations
    loopback: true
    on_program_change:
      - then:
          - logger.log:
              format: "Program %u on channel %u"
              args: [program, channel]

midi_uart:
  - id: din_1
    uart_id: uart_1
    thru: [din_2, midi_bus]
  - id: din_2
    uart_id: uart_2
    thru: [din_1, midi_bus]
```

### Increasing UART buffers for large SysEx messages

Use `rx_buffer_size` to make sure the UART has enough buffer space if you expect to receive large
SysEx messages (see [Limitations](#limitations)).

```yaml
uart:
  - id: uart_din
    rx_pin: GPIO16
    tx_pin: GPIO17
    baud_rate: 31250
    rx_buffer_size: 512   # recommended if receiving large SysEx dumps

midi_uart:
  - id: din
    uart_id: uart_din
    sysex_max_length: 256
    on_sysex:
      - logger.log:
          format: "RX SysEx len=%u"
          args: ['(unsigned) data.size()']
```

### Send-only port with running status

```yaml
uart:
  - id: uart_out
    tx_pin: GPIO17
    baud_rate: 31250

midi_uart:
  - id: din_out
    uart_id: uart_out
    running_status: true

button:
  - platform: template
    name: All notes off
    on_press:
      - midi.send_control_change:
          id: din_out
          control: 123
          value: 0
```

## Hardware notes

- MIDI IN needs an opto-isolator (e.g. 6N138 or H11L1) between the DIN socket and the RX pin, as in the MIDI 1.0
  electrical specification. MIDI OUT at 3.3 V uses 33 Ω / 10 Ω resistors (MIDI 1.0 3.3 V spec update) or a buffer.
- On ESP8266, the only full hardware UART is the one used for logging and flashing; set `logger: baud_rate: 0`
  to use it for MIDI, or use software serial on other pins.

## Limitations

- At most `max_bytes_per_loop` (default `128`) bytes are read per main loop pass (MIDI delivers
  about 50 bytes per 16 ms pass at full speed). The UART's own receive buffer holds the rest, so
  keep the `uart` `rx_buffer_size` (defaults to 256) large enough for long SysEx dumps — especially
  if you raise `sysex_max_length` above 128, or alongside Wi-Fi, logging, or display updates that
  can briefly pause the main loop — and raise `max_bytes_per_loop` if needed for rapid bursts.
- Running status is only used for sending. Received running status is always understood.

## Support

Part of [open-show-rig](https://github.com/open-show-rig). If this is useful to you, please consider
[sponsoring the maintainer](https://github.com/sponsors/bibach).

## Acknowledgments

- The [ESPHome](https://esphome.io) project and its contributors.
- The original [UART MIDI input component](https://github.com/muxa/esphome-midi) by
  [muxa](https://github.com/muxa), and the [FortySevenEffects Arduino MIDI
  Library](https://github.com/FortySevenEffects/arduino_midi_library). This work grew from this
  excellent starting point, adding features and incorporating additional transports from the
  library's collection. This component has been rebuilt from scratch for modularity and to minimize
  dependencies, particularly on the Arduino framework, for broader compatibility with modern
  ESPHome.

*open-show-rig is an independent community project and is not affiliated with or endorsed by ESPHome
or the Open Home Foundation.*

## License

This project is licensed under the same dual-license arrangement as ESPHome:

- C++ runtime code: GPL-3.0-only
- Python and other files: MIT

See [LICENSE](LICENSE) for details.
