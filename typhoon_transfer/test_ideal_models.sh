set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
source "$root/project/spectre/env.sh"
python3 "$root/project/spectre/scripts/build_ideal_variants.py"
python3 - <<'PY'
from pathlib import Path
import sys,subprocess,json,datetime,numpy as np
root=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz');here=root/'project/spectre'
sys.path.insert(0,str(here/'scripts'))
from build_ideal_variants import OTA,SW
from psf_ascii import read_psf
raw=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')/('ideal_primitive_'+datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ'));raw.mkdir()
deck='simulator lang=spectre\n'+OTA.format(name='idealamp')+'\n'+SW.format(name='idealsw')+'''
vdd (vdd 0) vsource dc=1.8
vcm (cm 0) vsource dc=0.9
vp (ip 0) vsource dc=0.90000005
vn (im 0) vsource dc=0.89999995
iref (vdd bias) isource dc=35u
xa (0 bias vdd im ip cm on op) idealamp
vin (inp 0) vsource dc=0.6
xon (vdd 0 0 inp son) idealsw
xoff (vdd 0 vdd inp soff) idealsw
ron (son 0) resistor r=1000
roff (soff 0) resistor r=1000
dcOp dc
save op on bias son soff
'''
(raw/'input.scs').write_text(deck)
r=subprocess.run(['/eda/cadence/SPECTRE211/tools/bin/spectre','-64','input.scs','-format','psfascii','-raw','psf','+log','spectre.log'],cwd=str(raw),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=60)
if r.returncode:print(r.stdout.decode(errors='replace')[-6000:]);raise SystemExit(r.returncode)
d=read_psf(raw/'psf/dcOp.dc');values={k:float(d[k][0]) for k in ['op','on','bias','son','soff']}
assert abs(values['op']-.95)<1e-7 and abs(values['on']-.85)<1e-7,values
assert abs(values['bias']-.7)<1e-7,values
assert abs(values['son']-.6*1000/1001)<1e-8 and abs(values['soff'])<1e-8,values
result={'passed':True,'values':values,'run':str(raw),'checks':['OTA differential sign/gain and common mode','reference-current DC termination','sampler active-low polarity and resistance']}
(here/'ideal_variants/primitive_validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
PY
