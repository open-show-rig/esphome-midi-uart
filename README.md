# ESPHome MIDI over UART (`midi_uart`)

An [ESPHome](https://esphome.io) external component for classic 5-pin DIN (or TRS) MIDI, using an ESPHome
[`uart`](https://esphome.io/components/uart/) bus at 31250 baud. It is a transport for the
[`midi`](../esphome_midi) base component: every `midi_uart` port has all the options, triggers and actions of a
MIDI port, and can thru to and from any other MIDI port (virtual, USB, BLE, …).

> Status: work in progress. The API below describes the intended design and may still change.

## Installation

Both repositories are needed: this one and the `midi` base.

```yaml
external_components:
  - source: github://OWNER/esphome_midi        # placeholder until published
    components: [midi]
  - source: github://OWNER/esphome_midi_uart   # placeholder until published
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

## Configuration variables

- **uart_id** (*Optional*, ID): The `uart` bus. It must use 31250 baud, 8 data bits, no parity, 1 stop bit. It may
  have only `rx_pin` (receive only) or only `tx_pin` (send only).
- **running_status** (*Optional*, boolean): Leave out repeated status bytes when sending. Default `false`.
- All [MIDI port options, triggers and actions](../esphome_midi/README.md).

## License

Not yet chosen.
