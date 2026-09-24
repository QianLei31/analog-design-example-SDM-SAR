set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
python3 - <<'PY'
from pathlib import Path
p=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/env.sh')
p.write_bytes(p.read_text().encode('utf-8'));p.chmod(0o755)
PY
source "$root/project/spectre/env.sh"
python3 "$root/project/spectre/scripts/regenerate_design.py" > "$root/project/spectre/results/portable_rebuild.log"
cat "$root/project/spectre/rebuild_check/rebuild_verification.json"
python3 - <<'PY'
from pathlib import Path
import json,hashlib
r=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz')
manifest=json.loads((r/'manifests/source_manifest.json').read_text())
bad=[e['path'] for e in manifest['files'] if hashlib.sha256((r/e['path']).read_bytes()).hexdigest()!=e['sha256']]
print('\nOriginal migration files changed:',bad)
assert not bad
PY
