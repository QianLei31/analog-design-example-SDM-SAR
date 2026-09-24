set -e
python3 - <<'PY'
from pathlib import Path
import re,json
p=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz/20260922T085319Z_full_debug_32')
ls=(p/'spectre.log').read_text(errors='replace').splitlines()
for i,l in enumerate(ls):
 if 'ERROR (' in l or 'Important parameter' in l or re.match(r'^\s+(reltol|vabstol|iabstol|method|maxstep|lteratio|relref)\s*=',l):print('\n'.join(ls[max(0,i-1):i+5]))
print('psf sizes',[(f.name,f.stat().st_size) for f in (p/'psf').glob('*')])
f=next((p/'psf').glob('tran*'))
with f.open('rb') as h:
 h.seek(max(0,f.stat().st_size-16000));tail=h.read().decode('utf-8','replace')
print('tran tail','\n'.join(tail.splitlines()[-50:]))
root=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/docs')
ls=(root/'tran_help.txt').read_text().splitlines()
for i,l in enumerate(ls):
 if 'errpreset      reltol' in l:print('\n'.join(ls[i:i+28]));break
for i,l in enumerate(ls):
 if re.match(r'^\s*\d+\s+(maxiters|max_minstep|transres|relref)',l):print('\n'.join(ls[i:i+6]))
PY
