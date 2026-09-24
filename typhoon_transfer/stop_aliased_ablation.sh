python3 - <<'PY'
from pathlib import Path
import json,os,signal,time
root=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz')
b=root/'project/spectre/results/ideal_ablation_20260923T101016Z';s=json.loads((b/'batch_status.json').read_text())
def stop(pid,needle):
 p=Path('/proc/%d/cmdline'%pid)
 if p.exists() and needle in p.read_bytes().decode(errors='replace').replace('\0',' '):
  os.kill(pid,signal.SIGTERM);print('Stopped controller',pid)
# Stop only this batch's controllers, before stopping their Spectre processes.
stop(s['coordinator_pid'],str(b))
for case in s['stages']:
 st=json.loads((b/case/'stage_status.json').read_text())
 stop(st['worker_pid'],str(b))
 if st.get('SNDR_coordinator_pid'):stop(st['SNDR_coordinator_pid'],str(b/case))
 # The runner is stored in the per-job status; its command carries this case's model.
 p=b/case/'long_sndr/status.json'
 if p.exists():
  z=json.loads(p.read_text())
  if z.get('worker_pid'):stop(z['worker_pid'],str(b/(case+'.scs')))
# Actual raw dirs are different but previous coordinators incorrectly selected the first.
raw=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz/long_sndr')
for p in raw.glob('*/run_metadata.json'):
 m=json.loads(p.read_text());override=m['arguments'].get('model_override','')
 if not override.startswith(str(b)+'/'):continue
 pid=m.get('spectre_pid');cwd=Path('/proc/%s/cwd'%pid)
 if m['status']=='running' and cwd.exists() and cwd.resolve()==p.parent:
  os.killpg(pid,signal.SIGTERM);print('Stopped this variant Spectre',pid,override)
 m['status']='stopped_for_result_directory_isolation_fix';m['stop_reason']='Raw directory selection was ambiguous across three long_sndr jobs; restart with unique raw roots.'
 p.write_text(json.dumps(m,indent=2))
s['status']='superseded_directory_isolation_fix';s['reason']='All physical runs preserved; no results accepted from ambiguous metadata selection.'
(b/'batch_status.json').write_text(json.dumps(s,indent=2))
print('Preserved original noise run; its path is not selected by this script.')
PY
free -m
