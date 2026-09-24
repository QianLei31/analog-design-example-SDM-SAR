python3 - <<'PY'
from pathlib import Path
import json
b=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')
for d in sorted(b.glob('20260922T09*'))[-5:]:
 print('\nRUN',d.name)
 p=d/'spectre.log'
 if p.exists():
  lines=p.read_text(errors='replace').splitlines()
  for i,l in enumerate(lines):
   if any(k in l for k in ['Important parameter','reltol =','Total time','time steps','tran: time','ERROR (','WARNING (']):
    print('\n'.join(lines[i:i+3])[:1200])
  print('\n'.join(lines[-8:]))
PY
