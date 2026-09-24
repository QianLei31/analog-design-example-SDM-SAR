python3 - <<'PY'
from pathlib import Path
import json,re
b=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')
for d in sorted(b.glob('*full*'))[-2:]:
 m=json.loads((d/'run_metadata.json').read_text()); print(d.name,m['status'],m.get('elapsed_s'))
 print('\n'.join((d/'spectre.log').read_text(errors='replace').splitlines()[-10:]))
 if (d/'metrics.json').exists():print((d/'metrics.json').read_text())
 for raw in (d/'psf').glob('tran*.tran'):
  with raw.open('rb') as f:f.seek(max(0,raw.stat().st_size-10000));s=f.read().decode(errors='replace')
  t=re.findall(r'"time"\s+([0-9.eE+-]+)',s);print('Last saved time',t[-1] if t else None)
PY
