#!/usr/bin/env python3
"""Deterministic scenario tests for Second Press fail-closed batch controller."""

from __future__ import annotations

import math
import unittest

from firmware.state_machine import BatchController, Fault, State, Telemetry


class TestBatchController(unittest.TestCase):
    def _enter_stage1(self) -> BatchController:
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
                30,
                mass_g=120.0,
                chamber_temp_c=68.0,
                lid_closed=True,
                cassette_present=True,
                close_batch_cmd=True,
            )
        )
        self.assertEqual(c.state, State.STAGE1_HOLD)
        self.assertTrue(c.heater_enabled)
        self.assertFalse(c.chute_unlocked)
        return c

    def test_happy_path_unlocks_chute_only_at_ready(self) -> None:
        c = self._enter_stage1()
        c.step(
            Telemetry(
                630,
                mass_g=100.0,
                chamber_temp_c=68.0,
                lid_closed=True,
                cassette_present=True,
            )
        )
        self.assertEqual(c.state, State.STAGE2_DRY)
        self.assertFalse(c.chute_unlocked)
        # Dry time satisfied, but RH still high -> must NOT unlock yet.
        c.step(
            Telemetry(
                4300,
                mass_g=22.0,
                chamber_temp_c=58.0,
                lid_closed=True,
                cassette_present=True,
                dm_dt_g_per_min=0.02,
                rh_diff_pct=8.0,
            )
        )
        self.assertEqual(c.state, State.STAGE2_DRY)
        # Both endpoint thresholds met -> READY_TO_DROP.
        c.step(
            Telemetry(
                4400,
                mass_g=21.5,
                chamber_temp_c=58.0,
                lid_closed=True,
                cassette_present=True,
                dm_dt_g_per_min=0.02,
                rh_diff_pct=2.0,
            )
        )
        self.assertEqual(c.state, State.READY_TO_DROP)
        self.assertTrue(c.chute_unlocked)
        self.assertFalse(c.heater_enabled)
        c.step(
            Telemetry(
                4450,
                mass_g=0.0,
                chamber_temp_c=40.0,
                lid_closed=True,
                cassette_present=True,
                drop_complete_cmd=True,
            )
        )
        self.assertEqual(c.state, State.COMPLETE)
        self.assertFalse(c.chute_unlocked)

    def test_late_refill_locks_and_requires_cassette_removal(self) -> None:
        c = BatchController()
        c.step(
            Telemetry(
                0,
                mass_g=80.0,
                chamber_temp_c=22.0,
                lid_closed=False,
                cassette_present=True,
            )
        )
        # Allowed addition before cutoff (1800 s)
        c.step(
            Telemetry(
                600,
                mass_g=100.0,
                chamber_temp_c=22.0,
                lid_closed=False,
                cassette_present=True,
            )
        )
        self.assertEqual(c.state, State.INTAKE_OPEN)
        # Late addition past cutoff -> DISCARD_LOCKED
        c.step(
            Telemetry(
                1801,
                mass_g=110.0,
                chamber_temp_c=22.0,
                lid_closed=False,
                cassette_present=True,
            )
        )
        self.assertEqual(c.state, State.DISCARD_LOCKED)
        self.assertEqual(c.fault, Fault.ERR_LATE_REFILL)
        self.assertFalse(c.chute_unlocked)
        # Blind reset while cassette still seated MUST fail
        c.step(
            Telemetry(
                1810,
                mass_g=110.0,
                chamber_temp_c=22.0,
                lid_closed=True,
                cassette_present=True,
                reset_cmd=True,
            )
        )
        self.assertEqual(c.state, State.DISCARD_LOCKED)
        # Remove cassette, re-seat, then reset -> IDLE
        c.step(
            Telemetry(
                1820,
                mass_g=0.0,
                chamber_temp_c=22.0,
                lid_closed=False,
                cassette_present=False,
            )
        )
        c.step(
            Telemetry(
                1830,
                mass_g=0.0,
                chamber_temp_c=22.0,
                lid_closed=False,
                cassette_present=True,
                reset_cmd=True,
            )
        )
        self.assertEqual(c.state, State.IDLE)
        self.assertEqual(c.fault, Fault.NONE)

    def test_intake_timeout_locks(self) -> None:
        c = BatchController()
        c.step(
            Telemetry(
                0,
                mass_g=80.0,
                chamber_temp_c=22.0,
                lid_closed=False,
                cassette_present=True,
            )
        )
        c.step(
            Telemetry(
                2401,
                mass_g=80.0,
                chamber_temp_c=22.0,
                lid_closed=True,
                cassette_present=True,
                close_batch_cmd=True,
            )
        )
        self.assertEqual(c.state, State.DISCARD_LOCKED)
        self.assertEqual(c.fault, Fault.ERR_INTAKE_TIMEOUT)

    def test_power_loss_boot_and_midcycle_lock(self) -> None:
        booted = BatchController(boot_batch_active=True)
        self.assertEqual(booted.state, State.DISCARD_LOCKED)
        self.assertEqual(booted.fault, Fault.ERR_POWER_LOSS)
        self.assertFalse(booted.heater_enabled)
        self.assertFalse(booted.chute_unlocked)

        running = self._enter_stage1()
        running.step(
            Telemetry(
                100,
                mass_g=115.0,
                chamber_temp_c=68.0,
                lid_closed=True,
                cassette_present=True,
                power_restored_flag=True,
            )
        )
        self.assertEqual(running.state, State.DISCARD_LOCKED)
        self.assertEqual(running.fault, Fault.ERR_POWER_LOSS)

    def test_thermal_floor_dip_locks(self) -> None:
        c = self._enter_stage1()
        c.step(
            Telemetry(
                120,
                mass_g=115.0,
                chamber_temp_c=64.9,
                lid_closed=True,
                cassette_present=True,
            )
        )
        self.assertEqual(c.state, State.DISCARD_LOCKED)
        self.assertEqual(c.fault, Fault.ERR_THERMAL_FLOOR)
        self.assertFalse(c.heater_enabled)

    def test_lid_open_during_heating_locks(self) -> None:
        c = self._enter_stage1()
        c.step(
            Telemetry(
                120,
                mass_g=115.0,
                chamber_temp_c=68.0,
                lid_closed=False,
                cassette_present=True,
            )
        )
        self.assertEqual(c.state, State.DISCARD_LOCKED)
        self.assertEqual(c.fault, Fault.ERR_LID_OPEN)

    def test_nan_sensor_locks(self) -> None:
        c = self._enter_stage1()
        c.step(
            Telemetry(
                120,
                mass_g=115.0,
                chamber_temp_c=math.nan,
                lid_closed=True,
                cassette_present=True,
            )
        )
        self.assertEqual(c.state, State.DISCARD_LOCKED)
        self.assertEqual(c.fault, Fault.ERR_SENSOR_FAULT)
        self.assertFalse(c.chute_unlocked)


if __name__ == "__main__":
    unittest.main()
