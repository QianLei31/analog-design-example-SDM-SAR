set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
uptime
df -h /tmp/simcds/qianl21
python3 - <<'PY'
from pathlib import Path
import json,hashlib,os
root=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz')
for name in ['AGENTS.md','project/AGENTS.md','project/spectre/AGENTS.md']:
 p=root/name
 if p.exists():print('INSTRUCTIONS',p,p.read_text())
for p in (root/'project/spectre/scripts').glob('run_spectre.py'):
 print('RUNNER',p,hashlib.sha256(p.read_bytes()).hexdigest())
b=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')
for p in b.glob('*/run_metadata.json'):
 m=json.loads(p.read_text())
 if m['status']=='running':print('RUNNING',m['run'],m.get('spectre_pid'),Path('/proc/%s'%m.get('spectre_pid')).exists())
print('MODEL',hashlib.sha256((root/'project/spectre/models/sky130_sdm_tt.scs').read_bytes()).hexdigest())
PY
