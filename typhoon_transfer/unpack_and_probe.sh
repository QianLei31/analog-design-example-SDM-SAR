set -e
python3 - <<'PY'
from pathlib import Path
import tarfile,json,hashlib,os
root=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz')
archive=root/'sky130_sdm_migration.tar.gz'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='5d49ee71020f7a0bde69894e68f9b635cb14292a2340fae7338aaf4527239a42'
with tarfile.open(str(archive)) as tar:
 for member in tar.getmembers():
  p=(root/member.name).resolve()
  assert str(p).startswith(str(root)+'/') and member.isfile(),member.name
  assert not p.exists(),'Refusing to overwrite existing migration file: '+str(p)
 tar.extractall(str(root))
m=json.loads((root/'manifests/source_manifest.json').read_text())
for entry in m['files']:
 assert hashlib.sha256((root/entry['path']).read_bytes()).hexdigest()==entry['sha256'],entry['path']
report={'files_verified':len(m['files']),'all_hashes_match':True,'source_netlist_sha256':m['source_netlist_sha256']}
(root/'manifests/transfer_verification.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))

run=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz/license_smoke')
run.mkdir(exist_ok=True)
deck='''simulator lang=spectre
V0 (in 0) vsource type=pulse val0=0 val1=1 period=10n rise=100p fall=100p width=4.9n
R0 (in out) resistor r=1000
C0 (out 0) capacitor c=1p
simulatorOptions options reltol=1e-5 vabstol=1e-9 iabstol=1e-12 temp=27
tran tran stop=30n errpreset=conservative maxstep=100p
save in out
'''
(run/'input.scs').write_text(deck)
PY
cd /tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz/license_smoke
/eda/cadence/SPECTRE211/tools/bin/spectre -64 input.scs +aps +mt=4 -format psfascii -raw psf +log spectre.log > console.log 2>&1
tail -n 20 spectre.log
