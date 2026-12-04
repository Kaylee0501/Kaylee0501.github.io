#!/usr/bin/env python3
"""One entry point for build, preview, stop, and checks; honors this devbox's reaper."""
import argparse
import os
from pathlib import Path
import shlex
import subprocess
import sys
import time
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
DEVBOX = Path('/data/xintong/TTS-search/rllm-tree/rebuttal/exp')
REAPER = DEVBOX / 'run_reaped.py'
SPOOL = DEVBOX / 'spool'
JOB = 'kaylee-website-preview'


def checked(command):
    result = subprocess.run(command, cwd=ROOT, check=False)
    if result.returncode:
        raise SystemExit(result.returncode)


def health_check():
    if REAPER.exists():
        checked([sys.executable, str(DEVBOX / 'zcheck.py'), '10'])


def start_preview():
    if not REAPER.exists():
        os.execv(sys.executable, [sys.executable, str(ROOT / 'scripts/preview.py')])
    if (SPOOL / 'running' / f'{JOB}.json').exists() or (SPOOL / 'new' / f'{JOB}.json').exists():
        print('Preview already running or queued: http://127.0.0.1:8765/')
        return
    pid_path = SPOOL / 'reaperd.pid'
    if not pid_path.exists():
        raise SystemExit('The existing reaperd is unavailable; no service was launched.')
    command_line = Path('/proc') / pid_path.read_text().strip() / 'cmdline'
    if not command_line.exists() or b'reaperd.py' not in command_line.read_bytes():
        raise SystemExit('The existing reaperd is unavailable; no service was launched.')
    import socket
    with socket.socket() as probe:
        try:
            probe.bind(('127.0.0.1', 8765))
        except OSError:
            raise SystemExit('Port 8765 is occupied. No process was stopped and no service was launched.')
    log = ROOT.parent / 'website-review' / 'preview.log'
    log.parent.mkdir(exist_ok=True)
    command = shlex.join([sys.executable, str(ROOT / 'scripts/preview.py')])
    checked(['bash', str(DEVBOX / 'submit.sh'), JOB, str(log), command])
    for _ in range(40):
        try:
            with urlopen('http://127.0.0.1:8765/', timeout=1) as response:
                if response.status == 200:
                    print('Preview ready: http://127.0.0.1:8765/')
                    print('VS Code: Ports > Forward a Port > 8765 > Open in Browser.')
                    return
        except OSError:
            pass
        time.sleep(.25)
    raise SystemExit(f'Preview did not become ready. Inspect {log}; no launch retry was attempted.')


def stop_preview():
    if not REAPER.exists():
        print('On your local computer, stop the preview with Ctrl+C in its terminal.')
        return
    if not (SPOOL / 'running' / f'{JOB}.json').exists():
        if (SPOOL / 'new' / f'{JOB}.json').exists():
            raise SystemExit('Preview is still queued; wait for it to start, then stop again.')
        print('Preview is not running.')
        return
    (SPOOL / 'stop' / JOB).touch()
    for _ in range(60):
        if not (SPOOL / 'running' / f'{JOB}.json').exists():
            print('Preview stopped through reaperd.')
            return
        time.sleep(.25)
    print('Normal stop requested; reaperd is still cleaning up. Do not force-kill it.')


def main():
    # Replace this process with the guard before any work; never orphan a child.
    if REAPER.exists() and not os.environ.get('RUN_REAPED'):
        os.execv(sys.executable, [sys.executable, str(REAPER), '--', sys.executable, str(Path(__file__).resolve()), *sys.argv[1:]])
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('build', 'preview', 'stop', 'check'))
    args = parser.parse_args()
    if args.action == 'stop':
        stop_preview()
        health_check()
        return
    health_check()
    if args.action == 'build':
        from build import build, export_preview
        output = build()
        if REAPER.exists():
            export_preview(output, ROOT.parent / 'kaylee-website-preview.html')
        print('Built:', output)
    elif args.action == 'preview':
        start_preview()
    else:
        checked([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v'])
    health_check()


if __name__ == '__main__':
    main()
