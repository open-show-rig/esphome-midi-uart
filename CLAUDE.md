# esphome_midi_uart — agent guide

This repo holds the ESPHome external component `midi_uart`: DIN/TRS MIDI over an ESPHome `uart` bus. The workspace
guide one level up (`../CLAUDE.md`) is the authority on design; this file covers what is specific to this repo.

## Dependency on esphome_midi

- `midi_uart` is a transport for the `midi` base component in the sibling repo `../esphome_midi`. It relies on
  the contract described in `../esphome_midi/CLAUDE.md` (`MidiPort`, `MIDI_PORT_SCHEMA`, `register_midi_port`,
  `MidiStreamEncoder`).
- Test YAMLs reference both repos with **local relative paths**, assuming the sibling layout:
  ```yaml
  external_components:
    - source: { type: local, path: ../../esphome_midi/components }
    - source: { type: local, path: ../components }
  ```
  CI (or anyone without the sibling checkout) needs git sources for both instead.
- If a change here needs a change in the base, make it in `esphome_midi` with its own commit and re-run the base
  tests (`bash esphome_midi/tests/unit/run.sh` from the workspace root).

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

- `loop()` reads up to `MAX_BYTES_PER_LOOP` (128) bytes in 32-byte chunks with `available()` / `read_array()` and
  feeds them to `receive_bytes_()` (the base parser handles running status, real-time, SysEx).
- `send_message_()` encodes short messages with `MidiStreamEncoder` (optional running status) and writes SysEx
  straight from the message view, calling `note_sent()` so running status is cleared.
- Python checks the referenced `uart` config: a bus with pins but no `rx_pin` disables receiving, no `tx_pin`
  disables sending (`set_rx_enabled` / `set_tx_enabled`). Buses without pin options (host serial) do both.
- `uart.final_validate_device_schema(..., baud_rate=31250, data_bits=8, parity="NONE", stop_bits=1)` does the
  bus check; `check_uart_settings()` is deprecated in newer ESPHome and not used.

## Tests

From the workspace root: `esphome compile esphome_midi_uart/tests/<target>.yaml`.
As of the first version these had **not** been run (the `esphome` wrapper needed a TTY); see `../PROGRESS.md`.

## Conventions

- Follow `../CLAUDE.md` code style. No Arduino, no allocation in `loop()` or `send_message_()`.
- Keep `README.md` in sync with the implemented API.
- No LICENSE file until Brandon picks one.
