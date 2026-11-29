"""Compatibility entry point for the private-display Linux portable checks."""
from pathlib import Path
import runpy
import sys
if sys.platform!='linux':raise SystemExit('Use test-portable-release.py on Windows.')
runpy.run_path(str(Path(__file__).with_name('test-portable-release.py')),run_name='__main__')
