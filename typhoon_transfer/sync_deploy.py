"""Upload only project-local tooling, preserving transferred PDK and DUT sources."""
from pathlib import Path
import tarfile,subprocess
import remote
HERE=Path(__file__).resolve().parent
ROOT='/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz'
archive=HERE/'spectre_tooling.tar.gz'
with tarfile.open(archive,'w:gz') as out:
    for p in (HERE/'deploy').rglob('*'):
        if p.is_file():
            if p.suffix in ['.py','.sh','.md','.json']:p.write_bytes(p.read_bytes().replace(b'\r\n',b'\n'))
            out.add(p,arcname=p.relative_to(HERE/'deploy').as_posix(),recursive=False)
r=remote.copy_file(archive,ROOT+'/spectre_tooling.tar.gz');assert r.returncode==0,r.stderr
r=remote.exec_script('set -e\ncd '+ROOT+'\ntar xzf spectre_tooling.tar.gz\nchmod u+x project/spectre/run.sh\npython3 -m py_compile project/spectre/scripts/*.py\nbash -n project/spectre/env.sh project/spectre/run.sh\nbash project/spectre/run.sh audit\n',120)
print(r.stdout);assert r.returncode==0,r.stderr
