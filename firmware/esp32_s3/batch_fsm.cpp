#include "batch_fsm.h"

#include <math.h>

namespace second_press {

BatchFsm::BatchFsm(const Profile &profile, bool boot_batch_active)
    : profile_(profile) {
  if (boot_batch_active) {
    lock(Fault::ERR_POWER_LOSS);
  }
}

void BatchFsm::lock(Fault reason) {
  state_ = State::DISCARD_LOCKED;
  fault_ = reason;
  saw_cassette_removed_ = false;
}

bool BatchFsm::sensors_valid(const Telemetry &tel) const {
  if (!isfinite(tel.mass_g) || !isfinite(tel.chamber_temp_c) ||
      !isfinite(tel.dm_dt_g_per_min) || !isfinite(tel.rh_diff_pct)) {
    return false;
  }
  if (tel.mass_g < profile_.min_valid_mass_g ||
      tel.mass_g > profile_.max_valid_mass_g) {
    return false;
  }
  if (tel.chamber_temp_c < profile_.min_valid_temp_c ||
      tel.chamber_temp_c > profile_.max_valid_temp_c) {
    return false;
  }
  return true;
}

State BatchFsm::step(const Telemetry &tel) {
  if (!tel.cassette_present) {
    saw_cassette_removed_ = true;
  }

  if (tel.power_restored_flag && should_persist_active_batch()) {
    lock(Fault::ERR_POWER_LOSS);
    return state_;
  }

  if (state_ == State::DISCARD_LOCKED || state_ == State::COMPLETE) {
    if (tel.reset_cmd && saw_cassette_removed_ && tel.cassette_present) {
      state_ = State::IDLE;
      fault_ = Fault::NONE;
      has_intake_start_ = false;
      intake_start_sec_ = 0;
      stage_start_sec_ = 0;
      last_mass_g_ = 0.0f;
      saw_cassette_removed_ = false;
    }
    return state_;
  }

  if (!sensors_valid(tel)) {
    if (state_ != State::IDLE) {
      lock(Fault::ERR_SENSOR_FAULT);
    }
    return state_;
  }

  switch (state_) {
  case State::IDLE:
    if (tel.cassette_present && tel.mass_g >= 1.0f) {
      state_ = State::INTAKE_OPEN;
      has_intake_start_ = true;
      intake_start_sec_ = tel.now_sec;
      last_mass_g_ = tel.mass_g;
      saw_cassette_removed_ = false;
    }
    break;

  case State::INTAKE_OPEN: {
    if (!tel.cassette_present || !has_intake_start_) {
      lock(Fault::ERR_BOOT_INVALID);
      break;
    }
    const uint32_t elapsed = tel.now_sec - intake_start_sec_;
    if (elapsed > profile_.intake_refill_cutoff_sec &&
        tel.mass_g > last_mass_g_ + profile_.refill_delta_g) {
      lock(Fault::ERR_LATE_REFILL);
      break;
    }
    if (tel.mass_g > last_mass_g_) {
      last_mass_g_ = tel.mass_g;
    }
    if (elapsed > profile_.max_intake_sec) {
      lock(Fault::ERR_INTAKE_TIMEOUT);
      break;
    }
    if (tel.close_batch_cmd && tel.lid_closed) {
      state_ = State::STAGE1_HOLD;
      stage_start_sec_ = tel.now_sec;
    }
    break;
  }

  case State::STAGE1_HOLD:
    if (!tel.lid_closed || !tel.cassette_present) {
      lock(Fault::ERR_LID_OPEN);
    } else if (tel.chamber_temp_c < profile_.stage1_min_temp_c) {
      lock(Fault::ERR_THERMAL_FLOOR);
    } else if (tel.now_sec - stage_start_sec_ >= profile_.stage1_hold_sec) {
      state_ = State::STAGE2_DRY;
      stage_start_sec_ = tel.now_sec;
    }
    break;

  case State::STAGE2_DRY: {
    if (!tel.lid_closed || !tel.cassette_present) {
      lock(Fault::ERR_LID_OPEN);
      break;
    }
    if (tel.chamber_temp_c < profile_.stage2_min_temp_c) {
      lock(Fault::ERR_THERMAL_FLOOR);
      break;
    }
    const uint32_t elapsed = tel.now_sec - stage_start_sec_;
    if (elapsed >= profile_.stage2_min_dry_sec &&
        tel.dm_dt_g_per_min <= profile_.endpoint_dm_dt_g_per_min &&
        tel.rh_diff_pct <= profile_.endpoint_rh_diff_pct) {
      state_ = State::READY_TO_DROP;
    }
    break;
  }

  case State::READY_TO_DROP:
    if (tel.drop_complete_cmd) {
      state_ = State::COMPLETE;
      saw_cassette_removed_ = false;
    }
    break;

  case State::COMPLETE:
  case State::DISCARD_LOCKED:
    break;
  }

  return state_;
}

} // namespace second_press
