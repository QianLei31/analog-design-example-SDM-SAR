set -e
python3 - <<'PY'
from pathlib import Path
import re
r=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/docs')
for name in ['tran_help.txt','options_help.txt']:
 lines=(r/name).read_text().splitlines();count=0
 for i,l in enumerate(lines):
  if re.match(r'^\s*\d+\s+\w+',l) and re.search(r'lte|pivot|relref|discontinu|charge',l,re.I):
   print(name,'\n'.join(lines[i:i+5]));count+=1
   if count>25:break
PY
