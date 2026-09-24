python3 - <<'PY'
from pathlib import Path
import json,re,datetime,time
base=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/results')
now=datetime.datetime.utcnow();out={'checked_utc':now.isoformat()+'Z','runs':[]}
for label,pointer in [('noiseless','latest_sndr_job.txt'),('noise','latest_noise_sndr_job.txt')]:
 job=Path((base/pointer).read_text().strip());s=json.loads((job/'status.json').read_text())
 start=datetime.datetime.strptime(s['started_utc'].rstrip('Z'),'%Y-%m-%dT%H:%M:%S.%f');elapsed=(now-start).total_seconds()
 result={'kind':label,'job':str(job),'status':s['status'],'elapsed_s':elapsed,'stop_s':s['stop_s'],'started_utc':s['started_utc']}
 p=list(Path(s['scratch_root']).glob('*/run_metadata.json'))
 if p:
  m=json.loads(p[0].read_text());r=Path(m['run']);result.update(simulation_status=m['status'],returncode=m.get('returncode'),spectre_pid=m.get('spectre_pid'),alive=Path('/proc/%s'%m.get('spectre_pid')).exists())
  for raw in (r/'psf').glob('tran*.tran'):
   stat=raw.stat();result['waveform_age_s']=time.time()-stat.st_mtime
   with raw.open('rb') as f:f.seek(max(0,stat.st_size-30000));tail=f.read().decode(errors='replace')
   vals=re.findall(r'"time"\s+([0-9.eE+-]+)',tail)
   if vals:
    t=float(vals[-1]);result.update(last_sim_time_s=t,progress_percent=100*t/s['stop_s'],remaining_s_average=elapsed*(s['stop_s']-t)/t if t>0 else None)
  log=(r/'spectre.log').read_text(errors='replace');lines=log.splitlines();diag=[l.strip()[:400] for l in lines if 'ERROR (' in l or 'WARNING (' in l]
  result['diagnostic_count']=len(diag);result['last_diagnostics']=diag[-3:];result['log_tail']=lines[-7:]
  for evidence in ['startup_verification.json']:
   q=job/evidence
   if q.exists():
    old=json.loads(q.read_text());ot=old.get('last_saved_time_s');date=old.get('checked_utc')
    if ot is not None and date and result.get('last_sim_time_s',0)>ot:
     before=datetime.datetime.strptime(date.rstrip('Z'),'%Y-%m-%dT%H:%M:%S.%f');dt=(now-before).total_seconds();speed=(result['last_sim_time_s']-ot)/dt
     result['remaining_s_since_startup_check']=(s['stop_s']-result['last_sim_time_s'])/speed
  # Persist read-only progress measurements, allowing later recent-rate estimates.
  hist=job/'progress_checks.jsonl';previous=[]
  if hist.exists():
   for l in hist.read_text().splitlines():
    try:previous.append(json.loads(l))
    except ValueError:pass
  if 'last_sim_time_s' in result:
   for prev in reversed(previous):
    age=time.time()-prev['wall_unix_s'];advance=result['last_sim_time_s']-prev['sim_s']
    if age>=300 and advance>0:
     result['recent_interval_s']=age;result['remaining_s_recent']=(s['stop_s']-result['last_sim_time_s'])*age/advance;break
   with hist.open('a') as f:f.write(json.dumps({'wall_unix_s':time.time(),'sim_s':result['last_sim_time_s']})+'\n')
 q=job/'SNDR.json'
 if q.exists():result['SNDR']=json.loads(q.read_text())
 out['runs'].append(result)
print(json.dumps(out,indent=2))
PY
