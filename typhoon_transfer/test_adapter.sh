set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
mkdir -p "$root/project/spectre/scripts"
python3 - <<'PY'
from pathlib import Path
r=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz')
s=(r/'project/spectre/convert_models_upload.py').read_text()
(r/'project/spectre/scripts/convert_models.py').write_bytes(s.encode('utf-8'))
PY
python3 "$root/project/spectre/scripts/convert_models.py" --root "$root" --corner tt
python3 - <<'PY'
from pathlib import Path
r=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz')
base=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')
run=base/'ota_adapter_probe';run.mkdir(exist_ok=True)
old=(base/'ota_native_probe/input.scs').read_text()
start=old.index('vddsrc ')
new='simulator lang=spectre\ninclude "%s"\n'%(r/'project/spectre/models/sky130_sdm_tt.scs')+old[start:]
(run/'input.scs').write_text(new)
PY
cd /tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz/ota_adapter_probe
/eda/cadence/SPECTRE211/tools/bin/spectre -64 input.scs +aps +mt=4 -format psfascii -raw psf +log spectre.log > console.log 2>&1 || true
python3 - <<'PY'
from pathlib import Path
lines=Path('spectre.log').read_text(errors='replace').splitlines()
hits=[i for i,l in enumerate(lines) if 'ERROR (' in l or 'WARNING (' in l]
for i in hits[:12]:print('\n'.join(l[:450] for l in lines[i:i+3]))
print('warning/error entries',len(hits));print('\n'.join(lines[-12:]))
for f in Path('psf').glob('*'):print(f.name, f.stat().st_size)
PY
