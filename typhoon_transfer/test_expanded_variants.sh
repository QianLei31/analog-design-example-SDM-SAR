set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
source "$root/project/spectre/env.sh"
python3 "$root/project/spectre/scripts/build_expanded_variants.py"
python3 - <<'PY'
from pathlib import Path
import sys,subprocess,json,datetime,numpy as np
root=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz');here=root/'project/spectre';sys.path.insert(0,str(here/'scripts'))
from psf_ascii import read_psf
r=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')/('ideal_cmp_test_'+datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ'));r.mkdir()
deck='simulator lang=spectre\nahdl_include "'+str(here/'ideal_variants/ideal_cmp_core_v1.va')+'"\n'+'''
vdd (vdd 0) vsource dc=1.8
vp (sp 0) vsource type=pwl wave=[0 0.91 4n 0.91 4.1n 0.89 20n 0.89]
vn (sn 0) vsource dc=0.9
vrp (rp 0) vsource dc=0.9
vrn (rn 0) vsource dc=0.9
vclk (clk 0) vsource type=pulse val0=0 val1=1.8 delay=2n rise=100p fall=100p width=4n period=10n
xcmp (clk sp sn rp rn op on vdd 0) ideal_cmp_core_v1
tran tran stop=20n maxstep=10p errpreset=moderate
save clk sp sn op on
'''
(r/'input.scs').write_text(deck)
done=subprocess.run(['/eda/cadence/SPECTRE211/tools/bin/spectre','-64','input.scs','-format','psfascii','-raw','psf','+log','spectre.log'],cwd=str(r),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120)
if done.returncode:print(done.stdout.decode(errors='replace')[-9000:]);raise SystemExit(done.returncode)
d=read_psf(next((r/'psf').glob('tran*.tran')));check={}
for ns,target in [(1,(1.8,1.8)),(3.5,(1.8,0)),(5,(1.8,0)),(8,(1.8,1.8)),(14,(0,1.8))]:
 values=[float(np.interp(ns*1e-9,d['time'],d[k])) for k in ['op','on']];assert np.max(abs(np.array(values)-target))<1e-5,(ns,values,target);check[str(ns)+'ns']=values
record={'passed':True,'checks':check,'run':str(r),'meaning':'Polarity, rising-edge decision, decision hold despite input reversal, falling-edge precharge.'}
(here/'ideal_variants/comparator_validation.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2))
PY
