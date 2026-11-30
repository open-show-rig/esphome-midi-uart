"""DIN / TRS MIDI over an ESPHome uart bus, built on the `midi` base component."""

import logging

import esphome.codegen as cg
from esphome.components import midi, uart
import esphome.config_validation as cv
from esphome.const import CONF_DIRECTION, CONF_ID, CONF_RX_PIN, CONF_TX_PIN, CONF_UART_ID
import esphome.final_validate as fv
from esphome.types import ConfigType

_LOGGER = logging.getLogger(__name__)

AUTO_LOAD = ["midi"]
CODEOWNERS = ["@bibach"]
DEPENDENCIES = ["uart"]
DOMAIN = "midi_uart"
MULTI_CONF = True

CONF_CONNECTION_TIMEOUT = "connection_timeout"
CONF_MAX_BYTES_PER_LOOP = "max_bytes_per_loop"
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
            cv.Optional(CONF_MAX_BYTES_PER_LOOP, default=128): cv.int_range(
                min=1, max=8192
            ),
            cv.Optional(CONF_CONNECTION_TIMEOUT): cv.positive_time_period_milliseconds,
        }
    )
    .extend(midi.midi_port_schema(warn_on_self_thru=False))
    .extend(uart.UART_DEVICE_SCHEMA)
    .extend(cv.COMPONENT_SCHEMA)
)


def _uart_directions(port_conf: ConfigType, fconf) -> tuple[bool, bool]:
    """(receive, send) auto-detected from the UART bus referenced by `port_conf`.

    A bus with pins can only receive with an rx_pin and send with a tx_pin. Buses without pin options (e.g. a
    host serial port) do both.
    """
    uart_id = port_conf[CONF_UART_ID]
    for conf in fconf.get("uart", []):
        if conf[CONF_ID].id != uart_id.id:
            continue
        if CONF_RX_PIN not in conf and CONF_TX_PIN not in conf:
            return True, True
        return CONF_RX_PIN in conf, CONF_TX_PIN in conf
    return True, True


midi.register_direction_resolver(DOMAIN, _uart_directions)


def _final_validate(config: ConfigType) -> ConfigType:
    direction = config.get(CONF_DIRECTION)
    require_rx = direction in (midi.DIRECTION_INPUT, midi.DIRECTION_BOTH)
    require_tx = direction in (midi.DIRECTION_OUTPUT, midi.DIRECTION_BOTH)
    # MIDI is 31250 baud, 8N1. When `direction` is omitted neither pin is required so RX-only and TX-only
    # ports are auto-detected from the UART config.
    uart.final_validate_device_schema(
        DOMAIN,
        baud_rate=MIDI_BAUD_RATE,
        data_bits=8,
        parity="NONE",
        stop_bits=1,
        require_rx=require_rx,
        require_tx=require_tx,
    )(config)
    midi.final_validate_midi_port(config)
    if CONF_CONNECTION_TIMEOUT in config:
        rx, _ = midi.resolve_port_direction(config[CONF_ID], fv.full_config.get())
        if not rx:
            _LOGGER.warning(
                "MIDI UART port '%s' sets '%s', but has no RX (output-only); "
                "it will remain disconnected",
                config[CONF_ID],
                CONF_CONNECTION_TIMEOUT,
            )
    return config


FINAL_VALIDATE_SCHEMA = _final_validate


async def to_code(config: ConfigType) -> None:
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    await uart.register_uart_device(var, config)
    cg.add(var.set_running_status(config[CONF_RUNNING_STATUS]))
    cg.add(var.set_max_bytes_per_loop(config[CONF_MAX_BYTES_PER_LOOP]))
    if timeout := config.get(CONF_CONNECTION_TIMEOUT):
        cg.add(var.set_connection_timeout(timeout.total_milliseconds))
    await midi.register_midi_port(var, config)
