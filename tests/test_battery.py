#!/usr/bin/env python3
"""Behavior contract for the battery and power-profile status block."""

from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'i3blocks' / 'scripts' / 'battery'
BATTERY_ICON = '󰁹'
CHARGING_ICON = '󰂄'
PROFILE_ICONS = {
    'performance': '󱓞',
    'balanced': '󰾅',
    'power-saver': '󰌪',
}


class BatteryBehaviorTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.sys_root = self.root / 'sys'
        self.runtime = self.root / 'runtime'
        self.bin = self.root / 'bin'
        self.sys_root.mkdir()
        self.runtime.mkdir()
        self.bin.mkdir()

    def tearDown(self):
        self.tempdir.cleanup()

    def add_battery(self, name='BAT0', *, scope=None, kind='Battery',
                    status='Discharging', capacity=68):
        supplies = self.sys_root / 'class' / 'power_supply'
        if supplies.exists():
            for previous in supplies.iterdir():
                shutil.rmtree(previous)
        supply = supplies / name
        supply.mkdir(parents=True)
        (supply / 'type').write_text(f'{kind}\n')
        if scope is not None:
            (supply / 'scope').write_text(f'{scope}\n')
        (supply / 'status').write_text(f'{status}\n')
        (supply / 'capacity').write_text(f'{capacity}\n')
        return supply

    def add_powerprofilesctl(self, profile='balanced'):
        command = self.bin / 'powerprofilesctl'
        command.write_text(
            '#!/bin/sh\n'
            f"printf '%s\\n' '{profile}'\n"
        )
        command.chmod(0o755)

    def run_battery(self, *, powerprofilesctl=True, profile='balanced'):
        if powerprofilesctl:
            self.add_powerprofilesctl(profile)
        else:
            command = self.bin / 'powerprofilesctl'
            command.write_text('#!/bin/sh\nexit 127\n')
            command.chmod(0o755)
        env = dict(os.environ)
        env.update({
            'SYS_ROOT': str(self.sys_root),
            'XDG_RUNTIME_DIR': str(self.runtime),
            'PATH': f'{self.bin}:/usr/bin:/bin',
        })
        try:
            result = subprocess.run(
                [str(SCRIPT)], env=env, text=True, capture_output=True, check=False
            )
            return result.returncode, result.stdout.strip(), result.stderr.strip()
        except FileNotFoundError as error:
            # Keep a missing expected executable visible as a behavior failure,
            # rather than making it look like a test-runner/setup error.
            return 127, '', str(error)

    def assert_output(self, expected, *, powerprofilesctl=True):
        code, output, error = self.run_battery(powerprofilesctl=powerprofilesctl)
        self.assertEqual(code, 0, f'battery script exit status; stderr={error!r}')
        self.assertEqual(output, expected)

    def test_hides_when_no_battery_exists(self):
        self.assert_output('')

    def test_ignores_logitech_peripheral_battery_even_with_battery_type(self):
        self.add_battery('hidpp_battery_0', scope='Device')
        self.assert_output('')

    def test_bat0_like_name_is_a_system_battery(self):
        self.add_battery('BAT0', capacity=68)
        self.assert_output(f'{BATTERY_ICON} 68% | {PROFILE_ICONS["balanced"]} ')

    def test_scope_system_identifies_battery_with_nonstandard_name(self):
        self.add_battery('main_pack', scope='System', capacity=57)
        self.assert_output(f'{BATTERY_ICON} 57% | {PROFILE_ICONS["balanced"]} ')

    def test_charging_green_style_wraps_battery_only_and_overrides_low_level(self):
        self.add_battery('BAT0', status='Charging', capacity=8)
        self.assert_output(
            f'<span foreground="#00FF00">{CHARGING_ICON} 8%</span>'
            f' | {PROFILE_ICONS["balanced"]} '
        )

    def test_low_battery_thresholds_use_red_at_zero_through_fifteen(self):
        for capacity in (0, 15):
            with self.subTest(capacity=capacity):
                supply = self.add_battery(f'BAT{capacity}', capacity=capacity)
                self.assert_output(
                    f'<span foreground="#FF0000">{BATTERY_ICON} '
                    f'{capacity}%</span> | {PROFILE_ICONS["balanced"]} '
                )
                shutil.rmtree(supply)

    def test_low_battery_thresholds_use_amber_at_sixteen_through_thirty(self):
        for capacity in (16, 30):
            with self.subTest(capacity=capacity):
                self.add_battery(f'BAT{capacity}', capacity=capacity)
                self.assert_output(
                    f'<span foreground="#ffb52a">{BATTERY_ICON} '
                    f'{capacity}%</span> | {PROFILE_ICONS["balanced"]} '
                )

    def test_uncharged_normal_battery_is_not_wrapped_in_color_markup(self):
        self.add_battery('BAT0', capacity=31)
        self.assert_output(f'{BATTERY_ICON} 31% | {PROFILE_ICONS["balanced"]} ')

    def test_profile_names_map_to_their_icons(self):
        for profile, icon in PROFILE_ICONS.items():
            with self.subTest(profile=profile):
                self.add_battery('BAT0')
                code, output, error = self.run_battery(profile=profile)
                self.assertEqual(code, 0, f'battery script exit status; stderr={error!r}')
                self.assertEqual(output, f'{BATTERY_ICON} 68% | {icon} ')

    def test_missing_powerprofilesctl_hides_only_profile_icon(self):
        self.add_battery('BAT0', capacity=68)
        self.assert_output(
            f'{BATTERY_ICON} 68% ',
            powerprofilesctl=False,
        )


if __name__ == '__main__':
    unittest.main()
