"""Correct the FFT of existing data; never restarts or modifies Spectre."""
from pathlib import Path
import argparse,json,datetime,time,os
import numpy as np
from run_sndr import spectrum,write_json

def correct(job):
    result=json.loads((job/'SNDR.json').read_text())
    if result.get('analysis_revision')=='hann_no_unweighted_mean_v2':return
    data=np.loadtxt(str(job/'codes.csv'),delimiter=',',skiprows=1)
    assert data.shape[0]==8192
    revised,table=spectrum(.8*(2*data[:,1]/7-1))
    old=float(result['SNDR_dB']);preserve=['intrinsic_transient_noise_enabled']
    for k in preserve:
        if k in result:revised[k]=result[k]
    for name in ['SNDR.json','SNDR_REPORT.md','fft_spectrum.csv']:
        p=job/name;archive=job/(name+'.before_fft_correction')
        if p.exists() and not archive.exists():archive.write_bytes(p.read_bytes())
    result.update(revised);result['FFT_correction']={'previous_SNDR_dB':old,'corrected_utc':datetime.datetime.utcnow().isoformat()+'Z','reason':'Remove artificial Hann bin-1 contribution caused by subtracting the finite-record unweighted mean; match existing MATLAB sdm_measure.m.'}
    for k in ['measured_SNDR_at_least_100dB','measured_deterministic_SNDR_at_least_100dB']:
        if k in result:result[k]=bool(result['SNDR_dB']>=100)
    write_json(job/'SNDR.json',result)
    np.savetxt(str(job/'fft_spectrum.csv'),table,delimiter=',',header='frequency_Hz,power_V2_per_bin,power_dBV2_per_bin',comments='')
    p=job/'SNDR_REPORT.md'
    text=p.read_text(encoding='utf-8') if p.exists() else '# SNDR result\n'
    text=text.replace('%.3f dB'%old,'%.3f dB'%result['SNDR_dB'])
    # Regenerate displayed residual, preserving all simulator and noise notes.
    prior=json.loads((job/'SNDR.json.before_fft_correction').read_text())
    text=text.replace('%.9g V'%prior['inband_noise_plus_distortion_rms_V'],'%.9g V'%result['inband_noise_plus_distortion_rms_V'])
    text+='\nFFT 复核更正：取消 Hann 加窗前的非加权均值扣除，与原 MATLAB 测量一致。旧值 %.5f dB，更正为 %.5f dB；原结果保留为 *.before_fft_correction。这只重算已有码流，不修改电路或仿真。\n'%(old,result['SNDR_dB'])
    p.write_text(text,encoding='utf-8')
    status=job/'status.json'
    if status.exists():
        state=json.loads(status.read_text());state['SNDR_dB']=result['SNDR_dB'];state['analysis_revision']=result['analysis_revision'];write_json(status,state)
    print(job.name,old,'->',result['SNDR_dB'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--job',type=Path,required=True);p.add_argument('--wait',action='store_true');a=p.parse_args()
    deadline=time.monotonic()+96*3600
    while a.wait:
        s=json.loads((a.job/'status.json').read_text())
        if s['status']=='SNDR_computed':break
        if s['status'] in ['simulation_failed','launch_failed','postprocess_failed']:raise SystemExit('No completed spectrum: '+s['status'])
        if time.monotonic()>deadline:raise SystemExit('Postprocess wait deadline exceeded.')
        time.sleep(30)
    correct(a.job)
