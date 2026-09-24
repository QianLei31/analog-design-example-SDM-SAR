set -e
python3 - <<'PY'
from pathlib import Path
import json,re
base=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')
for p in sorted(base.glob('20*/run_metadata.json'))[-6:]:
 m=json.loads(p.read_text());print(p.parent.name,m.get('status'),m.get('elapsed_s'),m.get('returncode'))
 f=p.parent/'metrics.json'
 if f.exists():print(f.read_text()[:2600])
 else:
  log=p.parent/'spectre.log'
  if log.exists():
   lines=log.read_text(errors='replace').splitlines();print('\n'.join(lines[-9:]))
root=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/results')
for p in root.glob('launch*.log'):
 s=p.read_text(errors='replace')
 if 'Traceback' in s:print(p.name,s[-1500:])
PY
