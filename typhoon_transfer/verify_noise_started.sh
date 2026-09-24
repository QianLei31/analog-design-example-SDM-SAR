python3 - <<'PY'
from pathlib import Path
import json,re,datetime
base=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/results')
job=Path((base/'latest_noise_sndr_job.txt').read_text().strip());s=json.loads((job/'status.json').read_text());p=next(Path(s['scratch_root']).glob('*/run_metadata.json'));m=json.loads(p.read_text());r=Path(m['run']);log=(r/'spectre.log').read_text(errors='replace')
out={'checked_utc':datetime.datetime.utcnow().isoformat()+'Z','job':str(job),'status':m['status'],'spectre_pid':m['spectre_pid'],'process_alive':Path('/proc/%d'%m['spectre_pid']).exists(),'noise_settings':m['transient_noise'],'warnings_errors':[l.strip() for l in log.splitlines() if 'ERROR (' in l or 'WARNING (' in l]}
for raw in (r/'psf').glob('tran*.tran'):
 with raw.open('rb') as f:f.seek(max(0,raw.stat().st_size-20000));tail=f.read().decode(errors='replace')
 times=re.findall(r'"time"\s+([0-9.eE+-]+)',tail);out['last_saved_time_s']=float(times[-1]) if times else None
for key in ['maxstep','noisefmax','noisefmin','noiseseed']:
 v=re.findall(r'^\s*'+key+r'\s*=\s*(.+)$',log,re.M);out['effective_'+key]=v[-1] if v else None
(job/'startup_verification.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
PY
