# Deterministic Fail-Closed Batch Controller

This folder replaces Concept 0.1's paper fault panel with a **single, crystal-clear state machine** (a fixed list of allowed modes and rules for moving between them).

**Fail-closed** means: _whenever anything looks wrong — missing sensor, power cut, late refill, lid opened mid-cycle, or temperature dip — the controller locks the batch as `DISCARD_LOCKED`, refuses to unlock the dry mixing chute, blocks auto-restart, logs a reason code, and waits for a human to remove the cassette and reset._

> **Important honesty boundary:** `READY_TO_DROP` means _"the configured timer/temp/dry-endpoint curve finished with zero detected faults."_ It does **NOT** mean _"a sensor proved the food is pathogen-free or shelf-stable."_ Only a process authority can define safe profile parameters for a given recipe.

---

## States

```text
IDLE
  │  (gram 1 loaded, clean cassette present, lid closed/open per intake)
  ▼
INTAKE_OPEN  ──(late addition after cutoff OR intake > max window)──▶ DISCARD_LOCKED
  │  (user closes batch + lid locked + profile validated)
  ▼
STAGE1_HOLD  ──(power loss / temp < floor / sensor fault / lid open)──▶ DISCARD_LOCKED
  │  (hold time elapsed with temp >= floor)
  ▼
STAGE2_DRY   ──(power loss / temp < floor / sensor fault / lid open)──▶ DISCARD_LOCKED
  │  (configured min dry time + endpoint met)
  ▼
READY_TO_DROP  (dry chute unlocked ONLY here!)
  │  (flakes dropped -> mix -> extrude/press done)
  ▼
COMPLETE ──(cassette removed + operator reset)──▶ IDLE

DISCARD_LOCKED ──(MUST remove cassette AND press explicit reset)──▶ IDLE
```

Notice `DISCARD_LOCKED` has **no** timer expiry and **no** auto-restart on boot. Even if the wall power blinks and comes back 2 seconds later, booting with `in_progress = true` in non-volatile storage (NVS / EEPROM) forces an immediate transition to `DISCARD_LOCKED` with reason `ERR_POWER_LOSS`!

---

## Reason Codes

| Code                 | Meaning                                                                |
| -------------------- | ---------------------------------------------------------------------- |
| `NONE`               | No fault                                                               |
| `ERR_LATE_REFILL`    | Mass rose after intake cutoff window (fresh pulp added to aging batch) |
| `ERR_INTAKE_TIMEOUT` | Batch sat waiting past `max_intake_sec` before treatment began         |
| `ERR_POWER_LOSS`     | Reboot / brownout detected while a batch was active                    |
| `ERR_THERMAL_FLOOR`  | Chamber temperature dropped below profile floor mid-treatment          |
| `ERR_SENSOR_FAULT`   | Disconnected, NaN, out-of-range, or implausible sensor reading         |
| `ERR_LID_OPEN`       | Lid interlock opened during `STAGE1_HOLD` or `STAGE2_DRY`              |
| `ERR_BOOT_INVALID`   | Unrecognized persisted state or missing cassette at startup            |

---

## Files

- [state_machine.py](state_machine.py) — Zero-dependency Python simulator (run `python3 firmware/state_machine.py`).
- [test_state_machine.py](test_state_machine.py) — Automated tests covering happy path + every fault code.
- [esp32_s3/batch_fsm.h](esp32_s3/batch_fsm.h) and [esp32_s3/batch_fsm.cpp](esp32_s3/batch_fsm.cpp) — Matching C++17 module for Week 5 ESP32-S3 breadboard work (zero heap allocation, mirrors Python logic 1:1).
