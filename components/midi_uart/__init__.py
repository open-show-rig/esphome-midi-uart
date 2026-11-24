"""DIN / TRS MIDI over an ESPHome uart bus, built on the `midi` base component."""

import esphome.codegen as cg
from esphome.components import midi, uart
import esphome.config_validation as cv
from esphome.const import CONF_ID, CONF_RX_PIN, CONF_TX_PIN, CONF_UART_ID
from esphome.core import CORE
from esphome.types import ConfigType

AUTO_LOAD = ["midi"]
CODEOWNERS = ["@bibach"]
DEPENDENCIES = ["uart"]
DOMAIN = "midi_uart"
MULTI_CONF = True

CONF_RUNNING_STATUS = "running_status"

MIDI_BAUD_RATE = 31250

midi_uart_ns = cg.esphome_ns.namespace("midi_uart")
MidiUartPort = midi_uart_ns.class_(
    "MidiUartPort", cg.Component, uart.UARTDevice, midi.MidiPort
)

CONFIG_SCHEMA = (
    cv.Schema(
        {
            cv.GenerateID(): cv.declare_id(MidiUartPort),
            cv.Optional(CONF_RUNNING_STATUS, default=False): cv.boolean,
        }
    )
    .extend(midi.midi_port_schema(warn_on_self_thru=False))
    .extend(uart.UART_DEVICE_SCHEMA)
    .extend(cv.COMPONENT_SCHEMA)
)

# MIDI is 31250 baud, 8N1. Neither pin is required: receive-only and send-only ports are fine.
FINAL_VALIDATE_SCHEMA = uart.final_validate_device_schema(
    DOMAIN, baud_rate=MIDI_BAUD_RATE, data_bits=8, parity="NONE", stop_bits=1
)


def _uart_directions(uart_id) -> tuple[bool, bool]:
    """(receive, send) for the uart bus `uart_id`.

    A bus with pins can only receive with an rx_pin and send with a tx_pin. Buses without pin options (e.g. a
    host serial port) do both.
    """
    for conf in CORE.config.get("uart", []):
        if conf[CONF_ID].id != uart_id.id:
            continue
        if CONF_RX_PIN not in conf and CONF_TX_PIN not in conf:
            return True, True
        return CONF_RX_PIN in conf, CONF_TX_PIN in conf
    return True, True


async def to_code(config: ConfigType) -> None:
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    await uart.register_uart_device(var, config)
    cg.add(var.set_running_status(config[CONF_RUNNING_STATUS]))
    rx_enabled, tx_enabled = _uart_directions(config[CONF_UART_ID])
    if not rx_enabled:
        cg.add(var.set_rx_enabled(False))
    if not tx_enabled:
        cg.add(var.set_tx_enabled(False))
    await midi.register_midi_port(var, config)
