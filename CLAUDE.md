# esphome_midi_uart — agent guide

This repo holds the ESPHome external component `midi_uart`: DIN/TRS MIDI over an ESPHome `uart` bus. The workspace
guide one level up (`../CLAUDE.md`) is the authority on design; this file covers what is specific to this repo.

## Dependency on esphome_midi

- `midi_uart` is a transport for the `midi` base component in the sibling repo `../esphome_midi`. It relies on
  the contract described in `../esphome_midi/CLAUDE.md` (`MidiPort`, `MIDI_PORT_SCHEMA`, `register_midi_port`).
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
  __init__.py        schema (MIDI_PORT_SCHEMA + uart), 31250 baud final validation, codegen
  midi_uart.h/.cpp   MidiUartPort : Component, uart::UARTDevice, midi::MidiPort
tests/
  <target>.yaml      compile tests per platform that `uart` supports
```

## Tests

From the workspace root: `esphome compile esphome_midi_uart/tests/<target>.yaml`.

## Conventions

- Follow `../CLAUDE.md` code style. No Arduino, no allocation in `loop()` or `send_message_()`.
- Keep `README.md` in sync with the implemented API.
- No LICENSE file until Brandon picks one.
