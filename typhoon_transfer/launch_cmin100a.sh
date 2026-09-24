set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
python3 - <<'PY'
from pathlib import Path
import json,os,signal
b=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')
for tag in ['20260922T093720Z_full_reference_16','20260922T093809Z_full_state_precision_16','20260922T093810Z_full_state_reference_16']:
 p=b/tag/'run_metadata.json';m=json.loads(p.read_text());pid=m.get('spectre_pid')
 if m['status']=='running' and pid and Path('/proc/%d/cwd'%pid).resolve()==p.parent:
  os.killpg(pid,signal.SIGTERM);print('Stopped nonproductive diagnostic',tag)
PY
nohup python3 "$root/project/spectre/scripts/run_spectre.py" --profile precision --cycles 16 --warmup 4 --output strobe --threads 2 --relref sigglobal --cmin 1e-16 --maxiters 20 --timeout 300 > "$root/project/spectre/results/launch_precision_cmin100a.log" 2>&1 < /dev/null &
echo $!
