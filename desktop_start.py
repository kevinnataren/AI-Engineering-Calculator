#!/usr/bin/env python3
"""Opt-in launch at labwc login. Update only the known calculator entry."""
import os
from pathlib import Path
import shlex
import shutil
import tempfile


def enable(home, project):
    dest = home / '.config' / 'labwc' / 'autostart'
    if dest.is_symlink():
        raise ValueError('Autostart is a symlink. Review the target manually.')
    dest.parent.mkdir(parents=True, exist_ok=True)
    command = shlex.quote(str(project / 'start_calculator.sh')) + ' &'
    before = dest.read_text() if dest.exists() else ''
    lines = before.splitlines()
    old = str(home / 'AI_Calculator' / 'start_calculator.sh') + ' &'
    matches = [i for i,line in enumerate(lines)
               if 'start_calculator.sh' in line and not line.lstrip().startswith('#')]
    if len(matches) > 1 or any(lines[i].strip() not in (old, command) for i in matches):
        raise ValueError('Review existing calculator launcher in ' + str(dest))
    if matches:
        if lines[matches[0]].strip() == command:
            return 'Already enabled.'
        lines[matches[0]] = command
    else:
        lines.append(command)
    if dest.exists():
        with tempfile.NamedTemporaryFile(dir=dest.parent, prefix='autostart.backup.', delete=False) as backup:
            shutil.copy2(dest, backup.name)
            print('Previous configuration saved at', backup.name)
    with tempfile.NamedTemporaryFile('w', dir=dest.parent, delete=False) as f:
        f.write('\n'.join(lines) + '\n')
    if dest.exists():
        shutil.copymode(dest, f.name)
    os.replace(f.name, dest)
    return 'Enabled at next labwc login.'


if __name__ == '__main__':
    if os.geteuid() == 0:
        raise SystemExit('Run as the desktop user.')
    print(enable(Path.home(), Path(__file__).resolve().parent))
