set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
python3 - <<'PY'
from pathlib import Path
import json,os,signal
base=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')
for tag in ['20260922T091955Z_full_reference_16','20260922T091956Z_full_precision_16']:
 p=base/tag/'run_metadata.json'
 if p.exists():
  m=json.loads(p.read_text());pid=m.get('spectre_pid')
  if m.get('status')=='running' and pid and Path('/proc/%s/cwd'%pid).exists() and Path('/proc/%s/cwd'%pid).resolve()==p.parent:
   os.killpg(pid,signal.SIGTERM);print('Stopped slow diagnostic',tag)
PY
nohup python3 "$root/project/spectre/scripts/run_spectre.py" --profile precision --cycles 16 --warmup 4 --output strobe --threads 8 --relref sigglobal --cmin 1e-18 --timeout 600 > "$root/project/spectre/results/launch_precision_cmin1a.log" 2>&1 < /dev/null &
echo $! > "$root/project/spectre/results/launch_precision_cmin1a.pid"
nohup python3 "$root/project/spectre/scripts/run_spectre.py" --profile reference --cycles 16 --warmup 4 --output strobe --threads 8 --relref sigglobal --cmin 1e-19 --timeout 600 > "$root/project/spectre/results/launch_reference_cmin01a.log" 2>&1 < /dev/null &
echo $! > "$root/project/spectre/results/launch_reference_cmin01a.pid"
printf 'Started bounded cmin convergence checks.\n'
