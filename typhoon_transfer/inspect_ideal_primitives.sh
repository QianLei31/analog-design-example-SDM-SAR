set -e
bin=/eda/cadence/SPECTRE211/tools/bin/spectre
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
"$bin" -h relay > "$root/project/spectre/docs/relay_help.txt"
"$bin" -h vcvs > "$root/project/spectre/docs/vcvs_help.txt"
python3 - <<'PY'
from pathlib import Path
p=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre')
for f in ['relay_help.txt','vcvs_help.txt']:
 s=(p/'docs'/f).read_text();print(f);print('\n'.join(s.splitlines()[:105]))
print('NATIVE BLOCK STARTS')
s=(p/'models/sky130_sdm_tt.scs').read_text().splitlines()
for i,l in enumerate(s):
 if l.startswith(('subckt boot_switch','subckt ota1','subckt int1')):print('\n'.join(s[i:i+6])[:1500])
PY
