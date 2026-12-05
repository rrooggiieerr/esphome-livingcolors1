#pragma once

#include "esphome/core/component.h"
#include "esphome/components/sensor/sensor.h"
#include "esphome/components/livingcolors1/light/light.h"

namespace esphome {
namespace livingcolors1 {

#ifdef USE_LIVINGCOLORS1_COMMAND_HISTORY
/// Percentage of the light's last commands that were acknowledged, or acknowledged on the first attempt
class LivingColors1CommandSensor : public sensor::Sensor, public PollingComponent {
 public:
  void set_light_state(light::LightState *state) {
    this->light_ = static_cast<LivingColors1Light *>(state->get_output());
  }
  void set_first_attempt(bool first_attempt) { this->first_attempt_ = first_attempt; }
  void setup() override;
  void update() override;
  void dump_config() override;

 protected:
  LivingColors1Light *light_{nullptr};
  bool first_attempt_{false};
};
#endif

}  // namespace livingcolors1
}  // namespace esphome
