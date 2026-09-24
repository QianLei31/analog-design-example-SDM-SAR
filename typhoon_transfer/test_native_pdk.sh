set -e
python3 - <<'PY'
from pathlib import Path
root=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz')
run=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz/ota_native_probe');run.mkdir(exist_ok=True)
deck='''simulator lang=spice
.lib "%s" tt
.include "%s"
simulator lang=spectre
vddsrc (vdd 0) vsource dc=1.8
vcmsrc (vcm 0) vsource dc=0.9
vipsrc (ip 0) vsource dc=0.9 mag=0.5
vinsrc (im 0) vsource dc=0.9 mag=0.5 phase=180
irefsrc (vdd iref) isource dc=35u
xota (0 iref vdd im ip vcm on op) ota1
clp (op 0) capacitor c=17p
cln (on 0) capacitor c=17p
simulatorOptions options reltol=1e-6 vabstol=1e-9 iabstol=1e-12 temp=27 tnom=27
dcOp dc
ac ac start=1 stop=1G dec=40
save op on iref vddsrc:p
'''%(root/'pdk/sky130/continuous/sky130.lib.spice',root/'project/full_sdm/sdm3.spi')
(run/'input.scs').write_text(deck)
PY
cd /tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz/ota_native_probe
/eda/cadence/SPECTRE211/tools/bin/spectre -64 input.scs +aps +mt=4 -format psfascii -raw psf +log spectre.log > console.log 2>&1 || true
python3 - <<'PY'
from pathlib import Path
lines=Path('spectre.log').read_text(errors='replace').splitlines()
for i,l in enumerate(lines):
 if 'ERROR' in l or 'WARNING' in l:print('\n'.join(lines[i:i+5]))
print('\n'.join(lines[-15:]))
PY
/eda/cadence/SPECTRE211/tools/bin/spectre -h bsim4 > /project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/docs/bsim4_help.txt
