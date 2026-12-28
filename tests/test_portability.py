#!/usr/bin/env python3
from pathlib import Path
import os
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'i3blocks' / 'scripts'


def run(name: str, env: dict[str, str] | None = None):
    data = dict(os.environ)
    data.update(env or {})
    p = subprocess.run([SCRIPT / name], env=data, text=True, capture_output=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def main() -> int:
    failures: list[str] = []

    def check(label: str, got: str, expected: str) -> None:
        if got != expected:
            failures.append(f'{label}: expected {expected!r}, got {got!r}')

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        proc = root / 'proc'
        sysfs = root / 'sys'
        runtime = root / 'runtime'
        proc.mkdir()
        sysfs.mkdir()
        runtime.mkdir()
        (proc / 'stat').write_text('cpu  100 0 50 850 0 0 0 0 0 0\n')
        hw = sysfs / 'class/hwmon/hwmon0'
        hw.mkdir(parents=True)
        (hw / 'name').write_text('coretemp\n')
        (hw / 'temp1_input').write_text('61000\n')
        _, out, _ = run('cpu', {'PROC_ROOT': str(proc), 'SYS_ROOT': str(sysfs), 'XDG_RUNTIME_DIR': str(runtime)})
        check('Intel CPU temperature and usage', out, '󰻠 0% | 61°C ')

    with tempfile.TemporaryDirectory() as td:
        sysfs = Path(td) / 'sys'
        sysfs.mkdir()
        _, out, _ = run('gpu', {'SYS_ROOT': str(sysfs)})
        check('No GPU module text', out, '')

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        sysfs = root / 'sys'
        runtime = root / 'runtime'
        sysfs.mkdir()
        runtime.mkdir()
        card = sysfs / 'class/drm/card0/device'
        card.mkdir(parents=True)
        (card / 'gpu_busy_percent').write_text('34\n')
        hw = card / 'hwmon/hwmon1'
        hw.mkdir(parents=True)
        (hw / 'temp1_input').write_text('52000\n')
        _, out, _ = run('gpu', {'SYS_ROOT': str(sysfs), 'XDG_RUNTIME_DIR': str(runtime)})
        check('AMD/Intel sysfs GPU usage and temperature', out, '󰢮 34% | 52°C ')

    shims = Path(tempfile.mkdtemp())
    for tool in ('pamixer', 'pactl'):
        shim = shims / tool
        shim.write_text('#!/bin/sh\nexit 127\n')
        shim.chmod(0o755)
    _, out, _ = run('volume', {'PATH': f'{shims}:/usr/bin:/bin'})
    check('Missing audio tools fall back safely', out, '󰕾 n/a')

    no_player_path = Path(tempfile.mkdtemp())
    playerctl = no_player_path / 'playerctl'
    playerctl.write_text('#!/bin/sh\nexit 127\n')
    playerctl.chmod(0o755)
    _, out, _ = run('media', {'PATH': f'{no_player_path}:/usr/bin:/bin', 'HOME': '/tmp/no-such-home'})
    check('Missing media player hides output', out, '')

    _, out, _ = run('network', {'PATH': '/usr/bin:/bin', 'IP_CMD': '/bin/false', 'SYS_ROOT': '/nonexistent/sys'})
    check('Offline network fallback', out, '󰈀 offline')

    if failures:
        print('\n'.join(failures))
        return 1
    print('All i3blocks portability tests passed')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
