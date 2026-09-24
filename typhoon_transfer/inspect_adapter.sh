set -e
python3 - <<'PY'
from pathlib import Path
root=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz')
run=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz/ota_adapter_probe')
print((run/'psf/dcOp.dc').read_text())
print('AC_HEAD','\n'.join((run/'psf/ac.ac').read_text().splitlines()[:65]))
lines=(root/'project/spectre/docs/bsim4_help.txt').read_text().splitlines()
import re
for i,line in enumerate(lines):
 if re.match(r'^\s*\d+\s+(w=|nf=|wnflag|wf=)',line):print('\n'.join(lines[i:i+5]))
lines=(root/'project/spectre/docs/tran_help.txt').read_text().splitlines()
for i,line in enumerate(lines):
 if 'errpreset=' in line or 'errpreset parameter' in line or 'specified' in line and 'reltol' in line:
  print('\n'.join(lines[max(0,i-3):i+10]))
PY
