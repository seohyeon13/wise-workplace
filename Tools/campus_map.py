"""Exercise the live radar, yaw, position, prompt, quiet HUD and full-site plan."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name('campus_control.py')),init_globals={'radar_test':True})
