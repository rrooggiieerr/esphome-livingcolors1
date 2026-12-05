import esphome.codegen as cg
from esphome.components import light, sensor
import esphome.config_validation as cv
from esphome.const import (
    CONF_DEVICE_ID,
    CONF_ID,
    CONF_LIGHT_ID,
    CONF_NAME,
    DEVICE_CLASS_SIGNAL_STRENGTH,
    ENTITY_CATEGORY_DIAGNOSTIC,
    STATE_CLASS_MEASUREMENT,
    UNIT_DECIBEL_MILLIWATT,
    UNIT_PERCENT,
)
from esphome.core import CORE

from .. import livingcolors1_ns

DEPENDENCIES = ["livingcolors1", "light"]
CODEOWNERS = ["@rrooggiieerr"]

CONF_RSSI_VALUE = "rssi"
CONF_LQI_VALUE = "lqi"
CONF_COMMAND_SUCCESS = "command_success"
CONF_FIRST_ATTEMPT_SUCCESS = "first_attempt_success"

LivingColors1LightState = livingcolors1_ns.class_(
    "LivingColors1LightState", light.LightState
)
LivingColors1CommandSensor = livingcolors1_ns.class_(
    "LivingColors1CommandSensor", sensor.Sensor, cg.PollingComponent
)

# The sensors with the suffix of their name
_SENSORS = (
    (CONF_RSSI_VALUE, "RSSI"),
    (CONF_LQI_VALUE, "LQI"),
    (CONF_COMMAND_SUCCESS, "Command success"),
    (CONF_FIRST_ATTEMPT_SUCCESS, "First attempt success"),
)


def _light_config(light_id):
    # From the raw config, which has packages and !extend resolved already
    lights = (CORE.raw_config or {}).get("light") or []
    for light_config in lights if isinstance(lights, list) else [lights]:
        if isinstance(light_config, dict) and str(light_config.get(CONF_ID)) == str(
            light_id
        ):
            return light_config
    return {}


def _from_light(config):
    # Name the sensors after their light and put them on its device, also when changed with !extend.
    # Before validation, as an entity needs a name by then and the duplicate name check uses the
    # device; hence the raw config.
    if not isinstance(config, dict) or CONF_LIGHT_ID not in config:
        return config
    light_config = _light_config(config[CONF_LIGHT_ID])
    name = light_config.get(CONF_NAME)
    # A light named None uses the device name, its sensors then only get the suffix
    if name is None or str(name).lower() == "none":
        name = ""
    config = config.copy()
    for key, suffix in _SENSORS:
        if key in config:
            sensor_config = config[key].copy() if isinstance(config[key], dict) else {}
            sensor_config.setdefault(CONF_NAME, f"{name} {suffix}".strip())
            if CONF_DEVICE_ID in light_config:
                sensor_config.setdefault(CONF_DEVICE_ID, light_config[CONF_DEVICE_ID])
            config[key] = sensor_config
    return config


def _command_sensor_schema(icon):
    return sensor.sensor_schema(
        LivingColors1CommandSensor,
        unit_of_measurement=UNIT_PERCENT,
        icon=icon,
        state_class=STATE_CLASS_MEASUREMENT,
        entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
        accuracy_decimals=0,
    ).extend(cv.polling_component_schema("60s"))


CONFIG_SCHEMA = cv.All(
    _from_light,
    cv.Schema(
        {
            cv.Optional(CONF_RSSI_VALUE): sensor.sensor_schema(
                unit_of_measurement=UNIT_DECIBEL_MILLIWATT,
                device_class=DEVICE_CLASS_SIGNAL_STRENGTH,
                state_class=STATE_CLASS_MEASUREMENT,
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
                accuracy_decimals=1,
            ),
            cv.Optional(CONF_LQI_VALUE): sensor.sensor_schema(
                state_class=STATE_CLASS_MEASUREMENT,
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
                accuracy_decimals=0,
            ),
            # Share of the light's last commands that were acknowledged
            cv.Optional(CONF_COMMAND_SUCCESS): _command_sensor_schema(
                "mdi:send-check-outline"
            ),
            # Share of the light's last commands acknowledged on the first attempt
            cv.Optional(CONF_FIRST_ATTEMPT_SUCCESS): _command_sensor_schema(
                "mdi:numeric-1-circle-outline"
            ),
        },
    ).extend(
        {
            # The light publishes the signal of its lamp's answers
            cv.Required(CONF_LIGHT_ID): cv.use_id(LivingColors1LightState),
        }
    ),
    cv.has_at_least_one_key(
        CONF_RSSI_VALUE,
        CONF_LQI_VALUE,
        CONF_COMMAND_SUCCESS,
        CONF_FIRST_ATTEMPT_SUCCESS,
    ),
)


async def to_code(config):
    light_state = await cg.get_variable(config[CONF_LIGHT_ID])
    if rssi_config := config.get(CONF_RSSI_VALUE):
        cg.add(light_state.set_rssi_sensor(await sensor.new_sensor(rssi_config)))
    if lqi_config := config.get(CONF_LQI_VALUE):
        cg.add(light_state.set_lqi_sensor(await sensor.new_sensor(lqi_config)))
    for key in (CONF_COMMAND_SUCCESS, CONF_FIRST_ATTEMPT_SUCCESS):
        if sensor_config := config.get(key):
            # The lights only keep a command history with one of these sensors
            cg.add_define("USE_LIVINGCOLORS1_COMMAND_HISTORY")
            var = await sensor.new_sensor(sensor_config)
            await cg.register_component(var, sensor_config)
            cg.add(var.set_light_state(light_state))
            if key == CONF_FIRST_ATTEMPT_SUCCESS:
                cg.add(var.set_first_attempt(True))
