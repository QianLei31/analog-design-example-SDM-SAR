find /eda/cadence -maxdepth 1 -type d -iname '*spectre*' -printf '%f\n'
python3 - <<'PY'
from pathlib import Path
p=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/docs')
for f in ['bsim4_help.txt','options_help.txt']:
 l=(p/f).read_text(errors='replace').splitlines()
 for i,x in enumerate(l):
  if any(w in x.lower() for w in ['bypass','checklimit','scale_m','rbodymod','cmin','device convergence','relax','mos_method']):
   print(f, '\n'.join(l[max(0,i-1):i+5])[:900])
PY
