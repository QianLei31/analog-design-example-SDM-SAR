python3 - <<'PY'
from pathlib import Path
import json,re,datetime
base=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/results')
b=Path((base/'latest_accuracy_batch.txt').read_text().strip())
s=json.loads((b/'batch_status.json').read_text());print('batch',s['status'],s['started_utc'])
for name,x in s['stages'].items():
 p=Path(x['scratch']);f=list(p.glob('*/run_metadata.json'))
 if not f:continue
 m=json.loads(f[0].read_text());r=Path(m['run']);print(name,m['status'],m.get('elapsed_s'),m.get('spectre_pid'))
 for raw in (r/'psf').glob('tran*.tran'):
  with raw.open('rb') as h:h.seek(max(0,raw.stat().st_size-20000));tail=h.read().decode(errors='replace')
  times=re.findall(r'"time"\s+([0-9.eE+-]+)',tail);print('saved_time_s',times[-1] if times else None)
 print('\n'.join((r/'spectre.log').read_text(errors='replace').splitlines()[-3:]))
print('now',datetime.datetime.utcnow().isoformat())
PY
