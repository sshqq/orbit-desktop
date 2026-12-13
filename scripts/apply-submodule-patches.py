#!/usr/bin/env python3
"""Apply patches/<submodule>.patch to Telegram/<submodule>; safe to rerun."""

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def git_apply(module, patch, *options):
    return subprocess.run(
        ['git', 'apply', '--ignore-whitespace', *options, str(patch)],
        cwd=module,
        capture_output=True,
        text=True)


for patch in sorted((ROOT / 'patches').glob('*.patch')):
    module = ROOT / 'Telegram' / patch.stem
    if git_apply(module, patch, '--reverse', '--check').returncode == 0:
        print('[OK] %s: already patched' % patch.stem)
        continue
    result = git_apply(module, patch)
    if result.returncode != 0:
        sys.exit('[ERROR] %s: %s' % (patch.stem, result.stderr.strip()))
    print('[OK] %s: patched' % patch.stem)
