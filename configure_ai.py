#!/usr/bin/env python3
"""Store the user's project key outside this checkout without shell history."""
import getpass
import os
import tempfile

from handheld import CONFIG


if __name__ == '__main__':
    key = getpass.getpass('OpenAI API key (hidden, blank to cancel): ').strip()
    if not key:
        raise SystemExit('Unchanged.')
    if any(c.isspace() for c in key):
        raise SystemExit('Invalid whitespace. Unchanged.')
    CONFIG.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile('w', dir=CONFIG, delete=False) as f:
        f.write(key + '\n')
    os.replace(f.name, CONFIG / 'OPENAI_API_KEY')
    print('Key saved for this user. An existing environment variable takes precedence.')
