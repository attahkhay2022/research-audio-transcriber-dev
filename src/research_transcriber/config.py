import os
from pathlib import Path
ROOT = Path(os.environ.get('RAT_HOME', Path.cwd())).resolve()
os.environ.setdefault('HF_HOME', str(ROOT / 'models'))
os.environ.setdefault('HF_HUB_DISABLE_TELEMETRY', '1')
os.environ.setdefault('PYANNOTE_METRICS_ENABLED', '0')
