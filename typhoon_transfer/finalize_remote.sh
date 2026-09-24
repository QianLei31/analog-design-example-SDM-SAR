set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
cd "$root"
bash project/spectre/run.sh audit
python3 - <<'PY'
from pathlib import Path
import json,hashlib,shutil,datetime
root=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz')
manifest=json.loads((root/'manifests/source_manifest.json').read_text());bad=[]
for item in manifest['files']:
 p=root/item['path']
 if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=item['sha256']:bad.append(item['path'])
assert not bad,bad
record={'original_files':len(manifest['files']),'mismatches':bad,'checked_utc':datetime.datetime.utcnow().isoformat()+'Z'}
(root/'manifests/final_source_verification.json').write_text(json.dumps(record,indent=2))
tooling=[]
for p in sorted((root/'project/spectre').rglob('*')):
 if p.is_file() and any(k in p.parts for k in ['scripts','models']) and p.suffix in ['.py','.scs','.json']:
  tooling.append({'path':str(p.relative_to(root)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(root/'manifests/spectre_tooling_manifest.json').write_text(json.dumps(tooling,indent=2))
# Preserve successful run evidence independently of the scratch filesystem.
audit=json.loads((root/'project/spectre/results/validation_summary.json').read_text())
for r in audit['runs']:
 if r.get('returncode')!=0:continue
 src=Path(r['raw_run']);dst=root/'project/spectre/results/evidence'/src.name;dst.mkdir(parents=True,exist_ok=True)
 for name in ['input.scs','models.scs','spectre.log','run_metadata.json','metrics.json','codes.csv']:
  if (src/name).exists():shutil.copyfile(str(src/name),str(dst/name))
 if r['case']=='full':
  for p in (src/'psf').glob('tran*.tran'):
   if p.stat().st_size<10*1024*1024:shutil.copyfile(str(p),str(dst/p.name))
print(json.dumps(record,indent=2))
print('Running:',[r['tag'] for r in audit['runs'] if r['status']=='running'])
PY
python3 project/spectre/scripts/write_status.py
tar czf validation_results.tar.gz README.md STATUS.md manifests/final_source_verification.json manifests/spectre_tooling_manifest.json project/spectre/results project/spectre/rebuild_check/rebuild_verification.json
