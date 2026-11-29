"""Generate native Linux .run/.deb and portable distributions through CyInstaller."""
from pathlib import Path
import runpy
import sys
if sys.platform != 'linux':raise SystemExit('Use the matching Linux engine and payload on Linux.')
runpy.run_path(str(Path(__file__).with_name('package-release.py')),run_name='__main__')
