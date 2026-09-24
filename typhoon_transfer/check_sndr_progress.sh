python3 - <<'PY'
from pathlib import Path
import json,re,datetime,os
base=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/results')
job=Path((base/'latest_sndr_job.txt').read_text().strip())
state=json.loads((job/'status.json').read_text())
now=datetime.datetime.utcnow()
started=datetime.datetime.strptime(state['started_utc'].rstrip('Z'),'%Y-%m-%dT%H:%M:%S.%f')
out={'now_utc':now.isoformat()+'Z','job':str(job),'status':state,'elapsed_wall_s':(now-started).total_seconds()}
files=list(Path(state['scratch_root']).glob('*/run_metadata.json'))
if files:
 m=json.loads(files[0].read_text());out['simulation_metadata']=m;r=Path(m['run']);pid=m.get('spectre_pid')
 out['spectre_process_alive']=Path('/proc/%s'%pid).exists()
 if out['spectre_process_alive']:
  out['spectre_cwd']=str(Path('/proc/%s/cwd'%pid).resolve())
 for raw in (r/'psf').glob('tran*.tran'):
  out['waveform_bytes']=raw.stat().st_size
  out['waveform_last_modified_utc']=datetime.datetime.utcfromtimestamp(raw.stat().st_mtime).isoformat()+'Z'
  with raw.open('rb') as f:f.seek(max(0,raw.stat().st_size-30000));tail=f.read().decode(errors='replace')
  vals=re.findall(r'"time"\s+([0-9.eE+-]+)',tail)
  if vals:
   t=float(vals[-1]);out['last_saved_time_s']=t;out['simulated_time_progress_percent']=100*t/state['stop_s']
   elapsed=out['elapsed_wall_s'];out['linear_remaining_wall_s']=(state['stop_s']-t)*elapsed/t if t>0 else None
   fs=state['fs_Hz'];first=145e-9;grid=int(round((t-first)*fs));warmup_end=1.001e-6+state['warmup_cycles']/fs
   out['estimated_retained_fft_samples']=max(0,min(state['NFFT'],grid-int((warmup_end-first)*fs)))
 log=(r/'spectre.log').read_text(errors='replace');lines=log.splitlines()
 diag=[l.strip()[:400] for l in lines if 'ERROR (' in l or 'WARNING (' in l]
 out['logged_warning_error_lines']=len(diag);out['last_diagnostics']=diag[-6:];out['log_tail']=lines[-16:]
for name in ['SNDR.json','SNDR_REPORT.md']:
 p=job/name
 if p.exists():out[name]=json.loads(p.read_text()) if name.endswith('.json') else p.read_text()
accuracy_pointer=base/'latest_accuracy_batch.txt'
if accuracy_pointer.exists():
 b=Path(accuracy_pointer.read_text().strip());p=b/'batch_status.json'
 if p.exists():
  s=json.loads(p.read_text());out['accuracy_batch']={'status':s['status'],'stages':{n:{'status':v.get('status'),'returncode':v.get('worker_returncode')} for n,v in s['stages'].items()}}
print(json.dumps(out,indent=2))
PY
