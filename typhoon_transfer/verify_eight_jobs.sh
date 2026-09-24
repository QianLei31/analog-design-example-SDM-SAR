python3 - <<'PY'
from pathlib import Path
import hashlib,json,re
root=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz');base=root/'project/spectre/results';b=Path((base/'latest_ideal_ablation.txt').read_text().strip());s=json.loads((b/'batch_status.json').read_text());checks=[];future_roots=[]
for case in s['stages']:
 stage=json.loads((b/case/'stage_status.json').read_text());r={'case':case,'status':stage['status']}
 raw=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')/b.name/case/'smoke'
 for p in raw.glob('*/run_metadata.json'):
  m=json.loads(p.read_text());pid=m.get('spectre_pid');r.update(spectre_pid=pid,alive=Path('/proc/%s'%pid).exists(),matches_variant=m['arguments']['model_override']==str(b/(case+'.scs')))
  log=(p.parent/'spectre.log').read_text(errors='replace');r['errors']=[l.strip() for l in log.splitlines() if 'ERROR (' in l]
  for f in (p.parent/'psf').glob('tran*.tran'):
   with f.open('rb') as h:h.seek(max(0,f.stat().st_size-5000));txt=h.read().decode(errors='replace')
   times=re.findall(r'"time"\s+([\deE.+-]+)',txt);r['last_saved_s']=float(times[-1]) if times else None
 job=b/case/'long_sndr';future_roots.append(job.name+'_'+hashlib.sha256(str(job).encode()).hexdigest()[:12]);checks.append(r)
assert len(set(future_roots))==8
assert all(c.get('matches_variant') for c in checks)
noise=Path((base/'latest_noise_sndr_job.txt').read_text().strip());n=json.loads((noise/'status.json').read_text());print('Original noise job',n['status'],n.get('spectre_pid'),Path('/proc/%s'%n.get('spectre_pid')).exists())
report={'batch':str(b),'checks':checks,'future_long_roots_are_distinct':True,'original_model_sha256':hashlib.sha256((root/'project/spectre/models/sky130_sdm_tt.scs').read_bytes()).hexdigest()}
(b/'startup_verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
PY
