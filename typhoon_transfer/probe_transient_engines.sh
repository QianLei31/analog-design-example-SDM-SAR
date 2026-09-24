set -e
python3 - <<'PY'
from pathlib import Path
import json,os,signal,subprocess,time
root=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz')
base=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')
for tag in ['20260922T090520Z_full_debug_16','20260922T090520Z_full_precision_16']:
 p=base/tag/'run_metadata.json'
 if p.exists():
  m=json.loads(p.read_text());pid=m.get('spectre_pid')
  if m.get('status')=='running' and pid and Path('/proc/%s/cwd'%pid).exists():
   if Path('/proc/%s/cwd'%pid).resolve()==p.parent:
    os.killpg(pid,signal.SIGTERM);print('Stopped stalled local test',tag)
bin='/eda/cadence/SPECTRE211/tools/bin/spectre'
results=[]
for engine,method in [('classic','gear2only'),('classic','traponly'),('aps','gear2only'),('aps','traponly')]:
 run=base/('inverter_'+engine+'_'+method);run.mkdir(exist_ok=True)
 text='''simulator lang=spectre
include "%s"
vddsrc (vdd 0) vsource dc=1.8
vin (in 0) vsource type=pulse val0=0 val1=1.8 delay=2n rise=500p fall=500p width=4.5n period=10n
xi (in out vdd 0) inv
cl (out 0) capacitor c=20f
opts options reltol=1e-5 vabstol=1e-9 iabstol=1e-13 temp=27 tnom=27
tran tran stop=30n errpreset=conservative method=%s maxiters=100 maxstep=100p
save in out
'''%(root/'project/spectre/models/sky130_sdm_tt.scs',method)
 (run/'input.scs').write_text(text)
 cmd=[bin,'-64','input.scs']+(['+aps','+mt=2'] if engine=='aps' else [])+['-format','psfascii','-raw','psf','+log','spectre.log']
 start=time.monotonic()
 with (run/'console.log').open('w') as stream:
  proc=subprocess.Popen(cmd,cwd=str(run),stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
  try:code=proc.wait(timeout=60)
  except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGTERM);proc.wait();code=124
 log=(run/'spectre.log').read_text(errors='replace')
 rows=[x.strip()[:450] for x in log.splitlines() if 'ERROR (' in x or 'WARNING (' in x]
 row={'engine':engine,'method':method,'returncode':code,'elapsed_s':time.monotonic()-start,'diagnostics':rows[:8]}
 results.append(row);print(json.dumps(row),flush=True)
(root/'project/spectre/results/engine_probe.json').write_text(json.dumps(results,indent=2))
PY
