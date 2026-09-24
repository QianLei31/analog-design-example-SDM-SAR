python3 - <<'PY'
from pathlib import Path
import json,sys
b=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')
for d in sorted(b.glob('20260922T09*'))[-4:]:
 print('\nRUN',d.name)
 p=d/'spectre.log'
 if p.exists():print('\n'.join(p.read_text(errors='replace').splitlines()[-18:]))
 if (d/'metrics.json').exists():print((d/'metrics.json').read_text())
sys.path.insert(0,'/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/scripts')
from psf_ascii import read_psf
p=b/'20260922T092527Z_full_precision_16'
d=read_psf(next((p/'psf').glob('tran*.tran')))
print('Completed time grid:',d['time'])
PY
