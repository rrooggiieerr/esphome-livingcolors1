#pragma once

#include "esphome/core/color.h"
#include "esphome/core/component.h"
#include "esphome/core/helpers.h"
#include "esphome/core/preferences.h"
#include "esphome/components/light/light_output.h"
#include "esphome/components/light/light_state.h"
#include "esphome/components/light/base_light_effects.h"
#include "esphome/components/light/esp_hsv_color.h"
#include "esphome/components/livingcolors1/livingcolors1.h"
#ifdef USE_SENSOR
#include "esphome/components/sensor/sensor.h"
#endif

namespace esphome {
namespace livingcolors1 {

class LivingColors1Light : public LivingColors1ClientComponent, public light::LightOutput {
 public:
  void setup() override;

  void dump_config() override;
  void setup_state(light::LightState *state) override;
  void write_state(light::LightState *state) override;
  light::LightTraits get_traits() override {
    auto traits = light::LightTraits();
    traits.set_supported_color_modes({light::ColorMode::RGB});
    return traits;
  }
  bool receive(uint64_t address, uint8_t *data, uint8_t length, float rssi, uint8_t lqi) override;
  bool receive(uint64_t address, uint8_t *data, uint8_t length) override;
#ifdef USE_SENSOR
  void set_rssi_sensor(sensor::Sensor *sensor) { this->rssi_sensor_ = sensor; }
  void set_lqi_sensor(sensor::Sensor *sensor) { this->lqi_sensor_ = sensor; }
#endif
  bool can_store_address() const override { return this->pairable_; }
  bool store_address(uint64_t address) override;
  bool replace_address(uint64_t address) override;
  void unpair(uint32_t remote_id) override;
  void set_address_key(uint32_t key) { this->address_key_ = key; }

 protected:
  light::LightState *state_{nullptr};
  // Set for a light without address in the YAML, it uses the address stored when pairing
  bool pairable_ = false;
  // Hash of the light's id, so the light can be renamed without losing its address
  uint32_t address_key_ = 0;
  ESPPreferenceObject address_pref_;
#ifdef USE_SENSOR
  // Signal of the lamp's answers
  sensor::Sensor *rssi_sensor_{nullptr};
  sensor::Sensor *lqi_sensor_{nullptr};
#endif

  void forget_address_();
  void set_external_state_(bool on, float red, float green, float blue, float brightness);
};

/// Leaves lights without address out of the config log, they are hidden
class LivingColors1LightState : public light::LightState {
 public:
  using light::LightState::LightState;
  void dump_config() override;
#ifdef USE_SENSOR
  // For the sensor platform, which refers to the light by this id
  void set_rssi_sensor(sensor::Sensor *sensor) { this->output_()->set_rssi_sensor(sensor); }
  void set_lqi_sensor(sensor::Sensor *sensor) { this->output_()->set_lqi_sensor(sensor); }

 protected:
  LivingColors1Light *output_() { return static_cast<LivingColors1Light *>(this->get_output()); }
#endif
};

class LivingColors1CycleLightEffect : public light::LightEffect {
 public:
  LivingColors1CycleLightEffect() : light::LightEffect("Color Cycle") {}

  /// Called when this effect is about to be removed
  void stop() override;

  /// Apply this effect. Use the provided state for starting transitions, ...
  void apply() override;

  /// Internal method called by the LightState when this light effect is registered in it.
  void init() {}

 protected:
  bool applied_ = false;
};

}  // namespace livingcolors1
}  // namespace esphome
