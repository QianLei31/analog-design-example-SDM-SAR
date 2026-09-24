set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
source "$root/project/spectre/env.sh"
python3 -m py_compile "$root/project/spectre/scripts/run_sndr.py"
python3 - <<'PY'
import sys,numpy as np
sys.path.insert(0,'/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/scripts')
from run_sndr import spectrum,NFFT
n=np.arange(NFFT);tone=.2*np.sin(2*np.pi*7*n/NFFT)
r,_=spectrum(tone+.2e-4*np.sin(2*np.pi*14*n/NFFT))
assert abs(r['SNDR_dB']-80)<1e-5,r
r2,_=spectrum(tone+.02*np.sin(2*np.pi*100*n/NFFT))
assert r2['SNDR_dB']>200,r2
print('FFT test: in-band second harmonic yields %.6f dB; out-of-band tone excluded.'%r['SNDR_dB'])
PY
tag="sndr_8k_$(date -u +%Y%m%dT%H%M%SZ)"
job="$root/project/spectre/results/$tag"
nohup python3 "$root/project/spectre/scripts/run_sndr.py" --job "$job" > "$root/project/spectre/results/${tag}_coordinator.log" 2>&1 < /dev/null &
pid=$!
printf '%s\n' "$job" > "$root/project/spectre/results/latest_sndr_job.txt"
printf 'COORDINATOR_PID=%s\nJOB=%s\n' "$pid" "$job"
sleep 6
kill -0 "$pid"
python3 - "$job" <<'PY'
from pathlib import Path
import sys,json,re
j=Path(sys.argv[1]);s=json.loads((j/'status.json').read_text())
raw=Path(s['scratch_root']);p=next(raw.glob('*/run_metadata.json'));m=json.loads(p.read_text());r=Path(m['run']);pid=m.get('spectre_pid')
print('spectre_pid',pid,'alive',Path('/proc/%s'%pid).exists(),'status',m['status'])
print('run',r)
deck=(r/'input.scs').read_text()
print('\n'.join(l for l in deck.splitlines() if l.startswith(('vipsrc','tran tran','simulatorOptions'))))
print('\n'.join((r/'spectre.log').read_text(errors='replace').splitlines()[-7:]))
PY
