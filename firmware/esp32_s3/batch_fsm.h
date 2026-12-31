#pragma once
// Second Press ESP32-S3 Fail-Closed Batch Controller (Scaffold)
// Mirrors firmware/state_machine.py 1:1 with zero heap allocation.
// NOTE: Default profile timings/temps are UNVALIDATED engineering placeholders.

#include <stdint.h>

namespace second_press {

enum class State : uint8_t {
  IDLE = 0,
  INTAKE_OPEN,
  STAGE1_HOLD,
  STAGE2_DRY,
  READY_TO_DROP,
  COMPLETE,
  DISCARD_LOCKED
};

enum class Fault : uint8_t {
  NONE = 0,
  ERR_LATE_REFILL,
  ERR_INTAKE_TIMEOUT,
  ERR_POWER_LOSS,
  ERR_THERMAL_FLOOR,
  ERR_SENSOR_FAULT,
  ERR_LID_OPEN,
  ERR_BOOT_INVALID
};

struct Profile {
  uint32_t intake_refill_cutoff_sec = 1800;
  uint32_t max_intake_sec = 2400;
  float refill_delta_g = 2.0f;
  uint32_t stage1_hold_sec = 600;
  float stage1_min_temp_c = 65.0f;
  uint32_t stage2_min_dry_sec = 3600;
  float stage2_min_temp_c = 55.0f;
  float endpoint_dm_dt_g_per_min = 0.05f;
  float endpoint_rh_diff_pct = 3.0f;
  float min_valid_temp_c = -10.0f;
  float max_valid_temp_c = 160.0f;
  float min_valid_mass_g = -5.0f;
  float max_valid_mass_g = 2500.0f;
};

struct Telemetry {
  uint32_t now_sec = 0;
  float mass_g = 0.0f;
  float chamber_temp_c = 0.0f;
  bool lid_closed = false;
  bool cassette_present = false;
  float dm_dt_g_per_min = 1.0f;
  float rh_diff_pct = 15.0f;
  bool close_batch_cmd = false;
  bool drop_complete_cmd = false;
  bool reset_cmd = false;
  bool power_restored_flag = false;
};

class BatchFsm {
public:
  explicit BatchFsm(const Profile &profile, bool boot_batch_active);

  State step(const Telemetry &tel);

  State state() const { return state_; }
  Fault fault() const { return fault_; }
  bool chute_unlocked() const {
    return state_ == State::READY_TO_DROP && fault_ == Fault::NONE;
  }
  bool heater_enabled() const {
    return (state_ == State::STAGE1_HOLD || state_ == State::STAGE2_DRY) &&
           fault_ == Fault::NONE;
  }
  // Persist this flag in ESP32 NVS immediately whenever state changes!
  bool should_persist_active_batch() const {
    return state_ == State::INTAKE_OPEN || state_ == State::STAGE1_HOLD ||
           state_ == State::STAGE2_DRY || state_ == State::READY_TO_DROP;
  }

private:
  void lock(Fault reason);
  bool sensors_valid(const Telemetry &tel) const;

  Profile profile_;
  State state_ = State::IDLE;
  Fault fault_ = Fault::NONE;
  bool has_intake_start_ = false;
  uint32_t intake_start_sec_ = 0;
  uint32_t stage_start_sec_ = 0;
  float last_mass_g_ = 0.0f;
  bool saw_cassette_removed_ = false;
};

} // namespace second_press
