# esphome-midi-uart — agent guide

This repo holds the ESPHome external component `midi_uart`: DIN/TRS MIDI over an ESPHome `uart` bus. The workspace
guide one level up (`../AGENTS.md`) is the authority on design; this file covers what is specific to this repo.

## Dependency on esphome-midi

- `midi_uart` is a transport for the `midi` base component in the sibling repo `../esphome-midi`. It relies on
  the contract described in `../esphome-midi/AGENTS.md` (`MidiPort`, `midi_port_schema`, `register_midi_port`,
  `MidiStreamEncoder`).
- Test YAMLs reference both repos with **local relative paths**, assuming the sibling layout:
  ```yaml
  external_components:
    - source: { type: local, path: ../../esphome-midi/components }
    - source: { type: local, path: ../components }
  ```
  CI (or anyone without the sibling checkout) needs git sources for both instead.
- If a change here needs a change in the base, make it in `esphome-midi` with its own commit and re-run the base
  tests (`bash esphome-midi/tests/unit/run.sh` from the workspace root).

## Layout

```
components/midi_uart/
  __init__.py        schema (MIDI_PORT_SCHEMA + uart device), 31250 8N1 final validation, codegen
  midi_uart.h/.cpp   MidiUartPort : Component, uart::UARTDevice, midi::MidiPort
tests/
  common.yaml        two UART ports with thru between them and into a virtual loopback bus
  <target>.yaml      esp32-idf, esp32-arduino, esp8266, rp2040, bk72xx (each defines uart_a / uart_b)
  esp32-idf-no-midi.yaml  no midi: block; receive-only and send-only buses
```

## How it works

- `loop()` reads up to `max_bytes_per_loop_` (default `128`, configurable `1–8192`) bytes in fixed 32-byte stack
  chunks with `available()` / `read_array()` and feeds them to `receive_bytes_()` (the base parser handles running
  status, real-time, SysEx).
- `send_message_()` encodes short messages with `MidiStreamEncoder` (optional running status) and writes SysEx
  straight from the message view, calling `note_sent()` so running status is cleared.
- Python registers `_uart_directions` via `midi.register_direction_resolver(DOMAIN, _uart_directions)`: when
  `direction` is omitted, a bus with pins but no `rx_pin` disables receiving and no `tx_pin` disables sending
  (buses without pin options, e.g. host serial, do both). `midi.register_midi_port()` applies the resolved
  `rx_enabled_` / `tx_enabled_` flags on `MidiPort`.
- `FINAL_VALIDATE_SCHEMA` runs `uart.final_validate_device_schema(..., baud_rate=31250, data_bits=8,
  parity="NONE", stop_bits=1, require_rx=..., require_tx=...)` (setting `require_rx` / `require_tx` when
  `direction` is explicitly configured) followed by `midi.final_validate_midi_port`. `check_uart_settings()` is
  deprecated in newer ESPHome and not used.
- The port becomes connected once startup completes and remains connected, unless `connection_timeout` is set,
  then the port starts disconnected, connects on any received MIDI message (including Active Sensing), and
  disconnects if no message arrives within the timeout.

## Tests

From the workspace root: `esphome compile esphome-midi-uart/tests/<target>.yaml`.

## Conventions

- Follow `../AGENTS.md` code style. No Arduino, no allocation in `loop()` or `send_message_()`.
- Keep `README.md` in sync with the implemented API.
