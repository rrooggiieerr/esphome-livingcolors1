#include "esphome/core/log.h"
#include "sensor.h"

#include <cmath>

namespace esphome {
namespace livingcolors1 {

static const char *const TAG = "livingcolors1.sensor";

#ifdef USE_LIVINGCOLORS1_COMMAND_HISTORY
void LivingColors1CommandSensor::setup() {
  // Hidden with its light while that has no address; the light loads its address before this runs
  if (!this->light_->has_address())
    this->set_internal(true);
}

void LivingColors1CommandSensor::dump_config() {
  if (!this->light_->has_address())
    return;
  LOG_SENSOR("", this->first_attempt_ ? "LivingColors first attempt success" : "LivingColors command success", this);
  LOG_UPDATE_INTERVAL(this);
}

void LivingColors1CommandSensor::update() {
  float percentage =
      this->first_attempt_ ? this->light_->get_first_attempt_success() : this->light_->get_command_success();
  // No commands yet, no percentage
  if (!std::isnan(percentage))
    this->publish_state(percentage);
}
#endif

}  // namespace livingcolors1
}  // namespace esphome
