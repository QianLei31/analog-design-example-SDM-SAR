set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
python3 - <<'PY'
from pathlib import Path
root=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz')
for name in ['tran_help.txt','bsim4_help.txt']:
 p=root/'project/spectre/docs'/name;l=p.read_text(errors='replace').splitlines()
 for i,s in enumerate(l):
  if (name=='tran_help.txt' and any(x in s.lower() for x in ['noisefmax','noisefmin','noiseseed','noiseupdate','noisescale','noisetype','noisefit','transient noise'])) or (name=='bsim4_help.txt' and any(x in s.lower() for x in ['fnoimod','tnoimod','noise=yes','noise=' ])):
   print('\n'.join(l[max(0,i-1):i+12])[:2200])
p=root/'project/spectre/models/sky130_sdm_tt.scs'
import re,collections
s=p.read_text();print('MODEL_NOISE_SWITCHES',dict(collections.Counter(re.findall(r'(?:fnoimod|tnoimod|noia|noib|noic|ef|af|kf)\s*=\s*\([^\n]+',s))))
PY
uptime
