#!/usr/bin/env python3
"""Read-only preflight. No captures, API spending, credential output or port opens."""
import importlib.util
import os
import platform
import shutil
import subprocess
from pathlib import Path
from handheld import COURSE, setting


def check(label, ok):
    print(('OK   ' if ok else 'CHECK') + '  ' + label)
    return bool(ok)


def main():
    print(platform.platform())
    ok = True
    for name in ['serial', 'tkinter', 'sympy', 'openai']:
        ok &= check(name, importlib.util.find_spec(name))
    ok &= check('Desktop display', os.getenv('DISPLAY'))
    ok &= check('OpenAI key present (validity unknown)', setting('OPENAI_API_KEY'))
    ok &= check('Course notes', COURSE.is_file() and COURSE.read_text().strip())
    port = setting('KEYPAD_PORT')
    ports = [port] if port else ['/dev/ttyACM0', '/dev/ttyUSB0']
    ok &= check('Keypad device permissions', any(os.access(p, os.R_OK | os.W_OK) for p in ports))
    if port == '/dev/serial0' and Path('/proc/cmdline').exists():
        consoles = ['console=serial0,', 'console=' + Path(port).resolve().name + ',']
        ok &= check('Serial console disabled', not any(s in Path('/proc/cmdline').read_text() for s in consoles))
    for args, token in [(['rpicam-still', '--list-cameras'], 'imx708'),
                        (['vcgencmd', 'get_throttled'], 'throttled=0x0')]:
        try:
            if not shutil.which(args[0]):
                raise FileNotFoundError
            r = subprocess.run(args, capture_output=True, timeout=12, text=True)
            ok &= check(' '.join(args), r.returncode == 0 and token in r.stdout + r.stderr)
        except (OSError, subprocess.TimeoutExpired):
            ok &= check(' '.join(args), False)
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
