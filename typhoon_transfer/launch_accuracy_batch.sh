set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
source "$root/project/spectre/env.sh"
python3 -m py_compile "$root/project/spectre/scripts/start_tran_accuracy.py"
python3 - <<'PY'
import sys,numpy as np
sys.path.insert(0,'/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/scripts')
from start_tran_accuracy import compare
a=np.zeros((3,8));a[:,0]=[1e-6,2e-6,3e-6]
b=a.copy();b[2,1]=1;b[:,2]=2e-6
r=compare(a,b)
assert r['identical_code_prefix_samples']==2 and r['first_different_code_time_s']==3e-6
assert abs(r['rms_state_difference_V'][0]-2e-6)<1e-15
assert not compare(a,a[:2])['comparable']
print('Comparison extraction sanity checks passed.')
PY
tag="accuracy_$(date -u +%Y%m%dT%H%M%SZ)"
batch="$root/project/spectre/results/$tag"
nohup python3 "$root/project/spectre/scripts/start_tran_accuracy.py" --batch "$batch" > "$root/project/spectre/results/${tag}_coordinator.log" 2>&1 < /dev/null &
coordinator_pid=$!
printf '%s\n' "$batch" > "$root/project/spectre/results/latest_accuracy_batch.txt"
printf 'COORDINATOR_PID=%s\nBATCH=%s\n' "$coordinator_pid" "$batch"
sleep 6
kill -0 "$coordinator_pid"
python3 - "$batch" <<'PY'
from pathlib import Path
import json,sys
b=Path(sys.argv[1]);state=json.loads((b/'batch_status.json').read_text())
for name,s in state['stages'].items():
 files=list(Path(s['scratch']).glob('*/run_metadata.json'))
 if files:
  m=json.loads(files[0].read_text());pid=m.get('spectre_pid')
  print(name,'status='+m['status'],'spectre_pid='+str(pid),'process_alive='+str(Path('/proc/%s'%pid).exists()),'run='+m['run'])
  log=Path(m['run'])/'spectre.log'
  if log.exists():print('\n'.join(log.read_text(errors='replace').splitlines()[-5:]))
 else:print(name,'starting; launcher log:',(b/(name+'_launcher.log')).read_text()[-1200:])
PY
