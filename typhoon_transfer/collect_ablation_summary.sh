python3 - <<'PY'
from pathlib import Path
import json,datetime,hashlib
root=Path('/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz');base=root/'project/spectre/results';b=Path((base/'latest_ideal_ablation.txt').read_text().strip());manifest=json.loads((b/'manifest.json').read_text());batch=json.loads((b/'batch_status.json').read_text());rows=[]
for case,st in batch['stages'].items():
 r={'case':case,'status':st['status']};job=b/case/'long_sndr'
 if (job/'SNDR.json').exists():
  s=json.loads((job/'SNDR.json').read_text());m=json.loads((job/'run_metadata.json').read_text())
  verified=m['adapter_sha256']==manifest['variants'][case]['variant_sha256'] and m['arguments']['model_override']==manifest['variants'][case]['file']
  assert verified,(case,'wrong variant')
  assert s['NFFT']==8192 and s['fs_Hz']==5120000 and not s['intrinsic_transient_noise_enabled']
  r.update(SNDR_dB=s['SNDR_dB'],delta_SNDR_dB=s['SNDR_dB']-manifest['baseline_SNDR_dB'],HD3_dBc=s['harmonic_buckets']['3']['dBc'],
   residual_nonharmonic_uV=s['nonharmonic_residual_rms_V']*1e6,total_ND_uV=s['inband_noise_plus_distortion_rms_V']*1e6,
   elapsed_h=m['elapsed_s']/3600,simulation_status=m['status'],code_checks=s['code_checks'],variant_hash_verified=verified,
   diagnostic_codes=sorted(set(x.split('):')[0]+')' for x in m.get('diagnostics',[]))),intrinsic_noise=s['intrinsic_transient_noise_enabled'])
 else:r['error_note']='Short transient minstep nonconvergence; no long FFT result.'
 rows.append(r)
out={'checked_utc':datetime.datetime.utcnow().isoformat()+'Z','batch':str(b),'baseline_SNDR_dB':manifest['baseline_SNDR_dB'],'baseline_HD3_dBc':manifest['baseline_HD3_dBc'],'cases':rows}
(b/'verified_summary.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
PY
