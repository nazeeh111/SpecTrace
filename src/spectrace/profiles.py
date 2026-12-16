"""Non-optional duties. A short input cannot delete an inconvenient check."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Duty:
    area: str
    key: str
    field: str
    op: str = "="
    unit: str = ""
    grade: str = "statement"
    label: str = ""


def lower(area, key, field, unit, grade="min", label=""):
    """Board must meet or exceed this component value."""
    return Duty(area, key, field, ">=", unit, grade, label)


def upper(area, key, field, unit, grade="max", label=""):
    """Board must stay at or below this component value."""
    return Duty(area, key, field, "<=", unit, grade, label)


def same(area, *keys):
    return [Duty(area, key, key) for key in keys]


COMMON = [
    Duty("fit", "footprint", "footprint"),
    lower("fit", "height_max", "clearance", "mm", "max"),
    Duty("pinout", "pins", "pins"),
    lower("power", "vdd_min", "vdd", "V"),
    upper("power", "vdd_max", "vdd", "V"),
    lower("power", "temp_min", "temperature", "C"),
    upper("power", "temp_max", "temperature", "C"),
    lower("power", "icc_max", "budget", "mA", "max", "Supply current"),
    lower("loaded logic", "vih", "driver_high", "V", "min", "Input high"),
    upper("loaded logic", "vil", "driver_low", "V", "max", "Input low"),
    upper("loaded logic", "input_max", "input_peak", "V"),
    lower("loaded logic", "iih_max", "source_reserve", "mA", "max"),
    lower("loaded logic", "iil_max", "sink_reserve", "mA", "max"),
    *same("topology", "drive"),
    *same("protocol", "protocol"),
    upper("timing", "rate_max", "rate", "kHz"),
    *same("startup", "boot"),
    lower("startup", "startup_max", "wait", "ns", "max", "Ready before first access"),
    *same("unpowered", "off_state"),
    upper("unpowered", "off_input_max", "off_peak", "V"),
    lower("unpowered", "ioff_max", "off_budget", "mA", "max"),
]
OUTPUT = [
    upper("loaded logic", "voh", "receiver_high", "V", "min", "Output high"),
    lower("loaded logic", "vol", "receiver_low", "V", "max", "Output low"),
    upper("loaded logic", "ioh_test", "load_high", "mA", "max"),
    upper("loaded logic", "iol_test", "load_low", "mA", "max"),
    upper("timing", "cl_max", "capacitance", "pF"),
    lower("timing", "delay_max", "delay_budget", "ns", "max", "Propagation delay"),
]
SYNC = [
    lower("timing", "setup_min", "setup", "ns"),
    lower("timing", "hold_min", "hold", "ns"),
    *same("protocol", "edge", "word", "bit_order"),
]
ADC = [
    *same("protocol", "coding", "commands", "registers", "reference"),
    lower("power", "ain_min", "analog", "V"),
    upper("power", "ain_max", "analog", "V"),
    upper("timing", "sample_max", "sample_rate", "ksps"),
    lower("timing", "acquire_min", "acquisition", "ns"),
    lower("timing", "convert_max", "conversion", "ns", "max"),
    upper("topology", "source_r_max", "source_r", "ohm"),
    upper("protocol", "resolution", "bits", "bit", "min"),
]
PIXEL = [
    *same("protocol", "order", "word", "bit_order"),
    *same("topology", "cascade"),
    lower("timing", "reset_min", "reset", "ns"),
    *[
        d
        for pulse in ("t0h", "t0l", "t1h", "t1l")
        for d in (
            lower("timing", pulse + "_min", pulse, "ns"),
            upper("timing", pulse + "_max", pulse, "ns"),
        )
    ],
]
BUS = [
    Duty("protocol", "stretch", "stretch", "requires"),
    Duty("protocol", "arbitration", "arbitration", "requires"),
    lower("timing", "setup_min", "setup", "ns"),
    lower("timing", "hold_min", "hold", "ns"),
    *same("topology", "open_drain"),
]
REPEATER = [
    lower("power", "vccb_min", "vccb", "V"),
    upper("power", "vccb_max", "vccb", "V"),
    Duty("topology", "b_accelerator", "b_accelerator", "requires"),
    *same("topology", "cascade"),
    *same("startup", "enable_idle"),
    lower("timing", "enable_setup_min", "enable_setup", "ns"),
    lower("timing", "enable_hold_min", "enable_hold", "ns"),
    lower("timing", "ab_max", "ab_budget", "ns", "max"),
    lower("timing", "ba_max", "ba_budget", "ns", "max"),
    upper("loaded logic", "b_vilc", "contending_low", "V"),
    lower("loaded logic", "b_vih", "b_driver_high", "V"),
    upper("loaded logic", "b_vil", "b_driver_low", "V"),
    lower("loaded logic", "b_vol", "b_receiver_low", "V", "max"),
    lower("loaded logic", "vol", "receiver_low", "V", "max"),
]
SPI_TARGET = [
    lower("timing", "sck_high_min", "sck_high", "ns"),
    lower("timing", "sck_low_min", "sck_low", "ns"),
    *same("protocol", "transfer_mode", "spi_mode", "cs", "image", "config_words", "io_map"),
]

PROFILES = {
    "spi-target": COMMON + OUTPUT + SYNC + SPI_TARGET,
    "logic": COMMON + OUTPUT + same("protocol", "function", "enable", "polarity"),
    "pixel": COMMON + PIXEL,
    "spi-adc": COMMON + OUTPUT + SYNC + ADC + same("protocol", "spi_mode", "cs"),
    "i2c": COMMON
    + BUS
    + same("protocol", "address", "commands", "registers", "word", "bit_order")
    + [lower("loaded logic", "vol", "receiver_low", "V", "max")],
    "repeater": COMMON + BUS + REPEATER,
}
BUS_SIDES = {"i2c": ("",), "repeater": ("", "b_")}
FW_FIELDS = {
    "sck_high",
    "sck_low",
    "transfer_mode",
    "image",
    "config_words",
    "io_map",
    "protocol",
    "rate",
    "wait",
    "edge",
    "word",
    "bit_order",
    "coding",
    "registers",
    "commands",
    "sample_rate",
    "bits",
    "order",
    "reset",
    "t0h",
    "t0l",
    "t1h",
    "t1l",
    "stretch",
    "arbitration",
    "function",
    "enable",
    "polarity",
    "spi_mode",
    "cs",
    "address",
    "enable_setup",
    "enable_hold",
    "setup",
    "hold",
}
