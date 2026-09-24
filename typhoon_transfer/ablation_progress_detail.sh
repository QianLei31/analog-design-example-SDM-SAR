python3 - <<'PY'
from pathlib import Path
import json,re,datetime,time
base=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/results');b=Path((base/'latest_ideal_ablation.txt').read_text().strip());s=json.loads((b/'batch_status.json').read_text());now=datetime.datetime.utcnow();report=[]
for case in s['stages']:
 st=json.loads((b/case/'stage_status.json').read_text());r={'case':case,'status':st['status']};p=b/case/'long_sndr/status.json'
 if p.exists():
  z=json.loads(p.read_text());run=Path(z['run']);start=datetime.datetime.strptime(z['started_utc'].rstrip('Z'),'%Y-%m-%dT%H:%M:%S.%f');elapsed=(now-start).total_seconds();r['elapsed_h']=elapsed/3600
  r['alive']=Path('/proc/%s'%z.get('spectre_pid')).exists()
  for f in (run/'psf').glob('tran*.tran'):
   size=f.stat().st_size;r['waveform_age_s']=time.time()-f.stat().st_mtime
   with f.open('rb') as h:h.seek(max(0,size-12000));tail=h.read().decode(errors='replace')
   vals=re.findall(r'"time"\s+([\d.eE+-]+)',tail)
   if vals:
    t=float(vals[-1]);r['last_time_us']=t*1e6;r['progress_percent']=100*t/z['stop_s'];r['remaining_h_average']=max(0,(z['stop_s']-t)*elapsed/t/3600)
  log=(run/'spectre.log').read_text(errors='replace');r['diagnostics']=[l.strip() for l in log.splitlines() if 'ERROR (' in l or 'WARNING (' in l][-4:]
 else:
  run=Path(st['smoke_run']);log=(run/'spectre.log').read_text(errors='replace');r['smoke_returncode']=st.get('returncode');r['elapsed_s']=st['smoke_result'].get('elapsed_s');r['log_tail']=log.splitlines()[-15:]
  for f in (run/'psf').glob('tran*.tran'):
   with f.open('rb') as h:h.seek(max(0,f.stat().st_size-6000));tail=h.read().decode(errors='replace')
   vals=re.findall(r'"time"\s+([\d.eE+-]+)',tail);r['last_smoke_time_us']=float(vals[-1])*1e6 if vals else None
  r['first_errors']=[l.strip() for l in log.splitlines() if 'ERROR (' in l][:3]
 report.append(r)
data={'checked_utc':now.isoformat()+'Z','batch':str(b),'cases':report};(b/'progress_snapshot.json').write_text(json.dumps(data,indent=2));print(json.dumps(data,indent=2))
PY
