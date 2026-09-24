set -e
python3 - <<'PY'
from pathlib import Path
import importlib.util,json
print('python_packages', {k:importlib.util.find_spec(k) is not None for k in ['numpy','scipy','pandas']})
root=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/docs')
for name in ['tran_help.txt','options_help.txt']:
    lines=(root/name).read_text().splitlines()
    keys=['errpreset','reltol','vabstol','iabstol','strobeperiod','strobeoutput','strobedelay','skipstart','method=','maxstep','relref','psfversion']
    for i,line in enumerate(lines):
        if any(k in line for k in keys):print(name, '\n'.join(lines[max(0,i-1):min(len(lines),i+5)]))
PY
