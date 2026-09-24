python3 - <<'PY'
from pathlib import Path
import json,os,signal,time
b=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')
for tag in ['20260922T095011123038Z_full_tt_tran_precise_16','20260922T095222745887Z_full_tt_tran_precise_16']:
 p=b/tag/'run_metadata.json';m=json.loads(p.read_text());pid=m.get('spectre_pid')
 if m['status']=='running' and pid and Path('/proc/%d/cwd'%pid).exists() and Path('/proc/%d/cwd'%pid).resolve()==p.parent:
  (p.parent/'diagnostic_stop.json').write_text(json.dumps({'reason':'Stopped diagnostic after recurring LTE relaxation; not accepted as a strict precision reference.'},indent=2))
  os.killpg(pid,signal.SIGTERM);print('Stopped',tag)
time.sleep(3)
PY
