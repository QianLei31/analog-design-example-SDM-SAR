set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
source "$root/project/spectre/env.sh"
python3 -m py_compile "$root/project/spectre/scripts/run_spectre.py" "$root/project/spectre/scripts/run_sndr.py"
tag="sndr_noise_8k_$(date -u +%Y%m%dT%H%M%SZ)"
job="$root/project/spectre/results/$tag"
nohup python3 "$root/project/spectre/scripts/run_sndr.py" --job "$job" --noisefmax 1e9 --noisefmin 625 --noiseseed 20260922 --timeout 345600 > "$root/project/spectre/results/${tag}_coordinator.log" 2>&1 < /dev/null &
pid=$!
printf '%s\n' "$job" > "$root/project/spectre/results/latest_noise_sndr_job.txt"
printf 'COORDINATOR_PID=%s\nJOB=%s\n' "$pid" "$job"
sleep 8
kill -0 "$pid"
python3 - "$job" <<'PY'
from pathlib import Path
import sys,json,re
j=Path(sys.argv[1]);s=json.loads((j/'status.json').read_text());raw=Path(s['scratch_root']);p=next(raw.glob('*/run_metadata.json'));m=json.loads(p.read_text());r=Path(m['run']);pid=m.get('spectre_pid')
print('spectre_pid',pid,'alive',Path('/proc/%s'%pid).exists(),'status',m['status'])
print('run',r)
deck=(r/'input.scs').read_text();print('\n'.join(l for l in deck.splitlines() if l.startswith('tran tran')))
lines=(r/'spectre.log').read_text(errors='replace').splitlines()
for i,l in enumerate(lines):
 if any(w in l.lower() for w in ['noisefmax','noisefmin','noiseseed','noise sources','noise source','transient noise','noisescale','error (','warning (']):print('\n'.join(lines[i:i+3])[:900])
print('\n'.join(lines[-6:]))
base=j.parent;old=Path((base/'latest_sndr_job.txt').read_text().strip());o=json.loads((old/'status.json').read_text());print('EXISTING_NOISELESS',o['status'],o.get('spectre_pid'),Path('/proc/%s'%o.get('spectre_pid')).exists())
PY
