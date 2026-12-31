#!/usr/bin/env python3
"""Hardware-independent fail-closed batch controller for Second Press.

Run directly for a plain-English walkthrough of normal + faulted batches:
    python3 firmware/state_machine.py

Honesty note: Completing Stage 2 means the configured curve ran without faults.
It does NOT prove safety or water activity (a_w) by itself.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum


class State(Enum):
    IDLE = "IDLE"
    INTAKE_OPEN = "INTAKE_OPEN"
    STAGE1_HOLD = "STAGE1_HOLD"
    STAGE2_DRY = "STAGE2_DRY"
    READY_TO_DROP = "READY_TO_DROP"
    COMPLETE = "COMPLETE"
    DISCARD_LOCKED = "DISCARD_LOCKED"


class Fault(Enum):
    NONE = "NONE"
    ERR_LATE_REFILL = "ERR_LATE_REFILL"
    ERR_INTAKE_TIMEOUT = "ERR_INTAKE_TIMEOUT"
    ERR_POWER_LOSS = "ERR_POWER_LOSS"
    ERR_THERMAL_FLOOR = "ERR_THERMAL_FLOOR"
    ERR_SENSOR_FAULT = "ERR_SENSOR_FAULT"
    ERR_LID_OPEN = "ERR_LID_OPEN"
    ERR_BOOT_INVALID = "ERR_BOOT_INVALID"


@dataclass(frozen=True)
class Profile:
    """Unvalidated engineering test profile — NOT a food-safety specification."""

    intake_refill_cutoff_sec: int = 1800  # 30 min: no fresh additions after this
    max_intake_sec: int = 2400  # 40 min: must start treatment before this
    refill_delta_g: float = 2.0  # Ignore < 2 g scale jitter
    stage1_hold_sec: int = 600  # Placeholder test hold (TBD by process authority!)
    stage1_min_temp_c: float = (
        65.0  # Placeholder test floor (TBD by process authority!)
    )
    stage2_min_dry_sec: int = 3600  # Placeholder min dry window (measure in Week 3!)
    stage2_min_temp_c: float = 55.0  # Placeholder drying floor
    endpoint_dm_dt_g_per_min: float = 0.05  # Placeholder stability threshold
    endpoint_rh_diff_pct: float = 3.0  # Placeholder exhaust-vs-ambient RH delta
    min_valid_temp_c: float = -10.0
    max_valid_temp_c: float = 160.0
    min_valid_mass_g: float = -5.0
    max_valid_mass_g: float = 2500.0


@dataclass(frozen=True)
class Telemetry:
    now_sec: int
    mass_g: float
    chamber_temp_c: float
    lid_closed: bool
    cassette_present: bool
    dm_dt_g_per_min: float = 1.0
    rh_diff_pct: float = 15.0
    close_batch_cmd: bool = False
    drop_complete_cmd: bool = False
    reset_cmd: bool = False
    power_restored_flag: bool = False


class BatchController:
    """Deterministic fail-closed FSM matching firmware/esp32_s3/batch_fsm.cpp."""

    def __init__(
        self, profile: Profile | None = None, boot_batch_active: bool = False
    ) -> None:
        self.profile = profile or Profile()
        self.state = State.IDLE
        self.fault = Fault.NONE
        self.intake_start_sec: int | None = None
        self.stage_start_sec: int | None = None
        self.last_mass_g: float = 0.0
        self.saw_cassette_removed: bool = False
        self.history: list[str] = []

        if boot_batch_active:
            self._lock(
                Fault.ERR_POWER_LOSS, 0, "Rebooted while batch was active in NVS"
            )

    @property
    def chute_unlocked(self) -> bool:
        """Physical dry/wet firewall gate: ONLY opens in READY_TO_DROP with zero faults."""
        return self.state is State.READY_TO_DROP and self.fault is Fault.NONE

    @property
    def heater_enabled(self) -> bool:
        """Heater permitted ONLY during active thermal stages with zero faults."""
        return (
            self.state in (State.STAGE1_HOLD, State.STAGE2_DRY)
            and self.fault is Fault.NONE
        )

    def _log(self, t_sec: int, msg: str) -> None:
        self.history.append(
            f"[{t_sec:>5d}s] {self.state.value:<14s} | {self.fault.value:<18s} | {msg}"
        )

    def _lock(self, fault: Fault, t_sec: int, detail: str) -> None:
        self.state = State.DISCARD_LOCKED
        self.fault = fault
        self.saw_cassette_removed = False
        self._log(t_sec, f"LOCKED: {detail}")

    def _sensors_valid(self, tel: Telemetry) -> bool:
        p = self.profile
        vals = (tel.mass_g, tel.chamber_temp_c, tel.dm_dt_g_per_min, tel.rh_diff_pct)
        if any(not math.isfinite(v) for v in vals):
            return False
        if not (p.min_valid_mass_g <= tel.mass_g <= p.max_valid_mass_g):
            return False
        if not (p.min_valid_temp_c <= tel.chamber_temp_c <= p.max_valid_temp_c):
            return False
        return True

    def step(self, tel: Telemetry) -> State:
        p = self.profile

        # Track cassette removal so DISCARD_LOCKED / COMPLETE cannot be bypassed by a blind button press.
        if not tel.cassette_present:
            self.saw_cassette_removed = True

        # Global fault: power loss event reported mid-run or on wake.
        if tel.power_restored_flag and self.state in (
            State.INTAKE_OPEN,
            State.STAGE1_HOLD,
            State.STAGE2_DRY,
            State.READY_TO_DROP,
        ):
            self._lock(
                Fault.ERR_POWER_LOSS,
                tel.now_sec,
                "Power interruption during active batch",
            )
            return self.state

        if self.state is State.DISCARD_LOCKED:
            if tel.reset_cmd and self.saw_cassette_removed and tel.cassette_present:
                self.state = State.IDLE
                self.fault = Fault.NONE
                self.intake_start_sec = None
                self.stage_start_sec = None
                self.last_mass_g = 0.0
                self.saw_cassette_removed = False
                self._log(
                    tel.now_sec, "Cassette removed + re-seated + operator reset -> IDLE"
                )
            return self.state

        if self.state is State.COMPLETE:
            if tel.reset_cmd and self.saw_cassette_removed and tel.cassette_present:
                self.state = State.IDLE
                self.intake_start_sec = None
                self.stage_start_sec = None
                self.last_mass_g = 0.0
                self.saw_cassette_removed = False
                self._log(tel.now_sec, "Clean reset -> IDLE")
            return self.state

        # Validate sensors in every active state (and before entering INTAKE_OPEN).
        if not self._sensors_valid(tel):
            if self.state is not State.IDLE:
                self._lock(
                    Fault.ERR_SENSOR_FAULT,
                    tel.now_sec,
                    "Invalid or disconnected sensor",
                )
            return self.state

        if self.state is State.IDLE:
            if tel.cassette_present and tel.mass_g >= 1.0:
                self.state = State.INTAKE_OPEN
                self.intake_start_sec = tel.now_sec
                self.last_mass_g = tel.mass_g
                self.saw_cassette_removed = False
                self._log(
                    tel.now_sec, f"First load {tel.mass_g:.1f} g started intake clock"
                )
            return self.state

        if self.state is State.INTAKE_OPEN:
            assert self.intake_start_sec is not None
            elapsed = tel.now_sec - self.intake_start_sec
            if not tel.cassette_present:
                self._lock(
                    Fault.ERR_BOOT_INVALID,
                    tel.now_sec,
                    "Cassette removed during intake",
                )
                return self.state
            if (
                elapsed > p.intake_refill_cutoff_sec
                and tel.mass_g > self.last_mass_g + p.refill_delta_g
            ):
                self._lock(
                    Fault.ERR_LATE_REFILL,
                    tel.now_sec,
                    f"Mass rose {self.last_mass_g:.1f}->{tel.mass_g:.1f} g past cutoff",
                )
                return self.state
            if tel.mass_g > self.last_mass_g:
                self.last_mass_g = tel.mass_g
            if elapsed > p.max_intake_sec:
                self._lock(
                    Fault.ERR_INTAKE_TIMEOUT,
                    tel.now_sec,
                    "Batch exceeded max intake window",
                )
                return self.state
            if tel.close_batch_cmd and tel.lid_closed:
                self.state = State.STAGE1_HOLD
                self.stage_start_sec = tel.now_sec
                self._log(tel.now_sec, "Batch closed + lid locked -> STAGE1_HOLD")
            return self.state

        if self.state is State.STAGE1_HOLD:
            assert self.stage_start_sec is not None
            if not tel.lid_closed or not tel.cassette_present:
                self._lock(
                    Fault.ERR_LID_OPEN,
                    tel.now_sec,
                    "Interlock opened during STAGE1_HOLD",
                )
                return self.state
            if tel.chamber_temp_c < p.stage1_min_temp_c:
                self._lock(
                    Fault.ERR_THERMAL_FLOOR,
                    tel.now_sec,
                    f"Temp {tel.chamber_temp_c:.1f} C < floor {p.stage1_min_temp_c:.1f} C",
                )
                return self.state
            if tel.now_sec - self.stage_start_sec >= p.stage1_hold_sec:
                self.state = State.STAGE2_DRY
                self.stage_start_sec = tel.now_sec
                self._log(tel.now_sec, "Stage 1 hold elapsed -> STAGE2_DRY")
            return self.state

        if self.state is State.STAGE2_DRY:
            assert self.stage_start_sec is not None
            if not tel.lid_closed or not tel.cassette_present:
                self._lock(
                    Fault.ERR_LID_OPEN,
                    tel.now_sec,
                    "Interlock opened during STAGE2_DRY",
                )
                return self.state
            if tel.chamber_temp_c < p.stage2_min_temp_c:
                self._lock(
                    Fault.ERR_THERMAL_FLOOR,
                    tel.now_sec,
                    f"Temp {tel.chamber_temp_c:.1f} C < floor {p.stage2_min_temp_c:.1f} C",
                )
                return self.state
            elapsed = tel.now_sec - self.stage_start_sec
            if (
                elapsed >= p.stage2_min_dry_sec
                and tel.dm_dt_g_per_min <= p.endpoint_dm_dt_g_per_min
                and tel.rh_diff_pct <= p.endpoint_rh_diff_pct
            ):
                self.state = State.READY_TO_DROP
                self._log(
                    tel.now_sec, "Configured dry curve complete -> chute unlocked"
                )
            return self.state

        if self.state is State.READY_TO_DROP:
            if tel.drop_complete_cmd:
                self.state = State.COMPLETE
                self.saw_cassette_removed = False
                self._log(tel.now_sec, "Drop/portion step finished -> COMPLETE")
            return self.state

        return self.state


def _run_demo() -> None:
    print("=== Demo 1: Normal Test Cycle (UNVALIDATED placeholder timings) ===")
    c = BatchController()
    c.step(
        Telemetry(
            0,
            mass_g=120.0,
            chamber_temp_c=22.0,
            lid_closed=False,
            cassette_present=True,
        )
    )
    c.step(
        Telemetry(
            60,
            mass_g=120.0,
            chamber_temp_c=68.0,
            lid_closed=True,
            cassette_present=True,
            close_batch_cmd=True,
        )
    )
    c.step(
        Telemetry(
            660,
            mass_g=105.0,
            chamber_temp_c=68.0,
            lid_closed=True,
            cassette_present=True,
        )
    )
    c.step(
        Telemetry(
            4260,
            mass_g=21.6,
            chamber_temp_c=58.0,
            lid_closed=True,
            cassette_present=True,
            dm_dt_g_per_min=0.02,
            rh_diff_pct=2.0,
        )
    )
    print(f"Chute unlocked now? {c.chute_unlocked}")
    c.step(
        Telemetry(
            4300,
            mass_g=0.0,
            chamber_temp_c=40.0,
            lid_closed=True,
            cassette_present=True,
            drop_complete_cmd=True,
        )
    )
    for line in c.history:
        print(" ", line)

    print(
        "\n=== Demo 2: Late Refill Fault (Must Lock & Block Reset Until Cassette Removed) ==="
    )
    c2 = BatchController()
    c2.step(
        Telemetry(
            0,
            mass_g=100.0,
            chamber_temp_c=22.0,
            lid_closed=False,
            cassette_present=True,
        )
    )
    c2.step(
        Telemetry(
            1900,
            mass_g=115.0,
            chamber_temp_c=22.0,
            lid_closed=False,
            cassette_present=True,
        )
    )
    c2.step(
        Telemetry(
            1910,
            mass_g=115.0,
            chamber_temp_c=22.0,
            lid_closed=True,
            cassette_present=True,
            reset_cmd=True,
        )
    )
    print(
        f"Still locked after blind reset? {c2.state.value} (chute_unlocked={c2.chute_unlocked})"
    )
    c2.step(
        Telemetry(
            1920,
            mass_g=0.0,
            chamber_temp_c=22.0,
            lid_closed=False,
            cassette_present=False,
        )
    )
    c2.step(
        Telemetry(
            1930,
            mass_g=0.0,
            chamber_temp_c=22.0,
            lid_closed=False,
            cassette_present=True,
            reset_cmd=True,
        )
    )
    for line in c2.history:
        print(" ", line)


if __name__ == "__main__":
    _run_demo()
