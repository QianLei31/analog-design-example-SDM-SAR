uptime
python3 - <<'PY'
from pathlib import Path
import json,datetime
base=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/results');p=base/'latest_ideal_ablation.txt'
if p.exists():
 b=Path(p.read_text().strip());s=json.loads((b/'batch_status.json').read_text());print('batch',str(b),s['status'])
 for case,v in s['stages'].items():
  print(case,v['status'],v.get('smoke_checks'),v.get('error'))
  if 'SNDR' in v:print('SNDR',v['SNDR']['SNDR_dB'])
  if 'smoke_result' in v:print('smoke diagnostics',v['smoke_result'].get('diagnostics',[])[:3])
  lp=b/case/'long_sndr/status.json'
  if lp.exists():
   ls=json.loads(lp.read_text());print('long',ls['status'],ls.get('run'),ls.get('spectre_pid'))
print('UTC',datetime.datetime.utcnow().isoformat())
PY
