set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
source "$root/project/spectre/env.sh"
python3 -m py_compile "$root/project/spectre/scripts/run_ideal_ablation.py" "$root/project/spectre/scripts/run_sndr.py" "$root/project/spectre/scripts/run_spectre.py"
tag="ideal_ablation_$(date -u +%Y%m%dT%H%M%SZ)"
batch="$root/project/spectre/results/$tag"
nohup python3 "$root/project/spectre/scripts/run_ideal_ablation.py" --batch "$batch" > "$root/project/spectre/results/${tag}_coordinator.log" 2>&1 < /dev/null &
pid=$!
printf '%s\n' "$batch" > "$root/project/spectre/results/latest_ideal_ablation.txt"
printf 'COORDINATOR_PID=%s\nBATCH=%s\n' "$pid" "$batch"
sleep 6
kill -0 "$pid"
python3 - "$batch" <<'PY'
from pathlib import Path
import json,sys
b=Path(sys.argv[1]);s=json.loads((b/'batch_status.json').read_text())
for case in s['stages']:
 p=b/case/'stage_status.json';st=json.loads(p.read_text());print(case,st['status'])
 raw=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')/b.name/case/'smoke'
 for f in raw.glob('*/run_metadata.json'):
  m=json.loads(f.read_text());print(m['status'],m.get('spectre_pid'),Path('/proc/%s'%m.get('spectre_pid')).exists(),m['arguments'].get('model_override'))
  print('\n'.join((f.parent/'spectre.log').read_text(errors='replace').splitlines()[-4:]))
PY
