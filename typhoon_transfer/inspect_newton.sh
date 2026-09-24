python3 - <<'PY'
from pathlib import Path
b=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')
for tag in ['20260922T085319Z_full_debug_32','20260922T092527Z_full_reference_16']:
 l=(b/tag/'spectre.log').read_text(errors='replace').splitlines()
 print(tag)
 for i,s in enumerate(l):
  if any(k in s for k in ['ERROR (','Top 10','Residue','residue too','update too']):print('\n'.join(l[max(0,i-3):i+45])[:8500])
PY
