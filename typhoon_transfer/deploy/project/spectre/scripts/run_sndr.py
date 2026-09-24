#!/usr/bin/env python3
"""Long deterministic full-transistor SDM run followed by in-band SNDR FFT."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,shutil,subprocess,sys,time
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
HERE=ROOT/'project/spectre'
FS=5.12e6;NFFT=8192;WARMUP=1024;BIN=7;FIN=BIN*FS/NFFT;BW=20000.0

def write_json(p,obj):
    q=p.with_suffix('.tmp');q.write_text(json.dumps(obj,indent=2));os.replace(str(q),str(p))

def spectrum(y,fs=FS,bw=BW,k=BIN):
    y=np.asarray(y,dtype=float);n=len(y)
    if n<1024 or not np.all(np.isfinite(y)):raise ValueError('Invalid FFT data.')
    dc=float(np.mean(y));w=.5-.5*np.cos(2*np.pi*np.arange(n)/n)
    # Match the project's MATLAB sdm_measure.m: a finite noise-shaped code
    # record has a boundary-dependent mean. Subtracting that unweighted mean
    # before Hann windowing injects an artificial bin-1 component.
    # Commanded input DC is zero; exclude FFT DC, retain all positive bins.
    z=np.fft.rfft(y*w);power=abs(z)**2/(n*np.sum(w*w));power[1:-1]*=2
    f=np.fft.rfftfreq(n,1/fs);inband=(f>0)&(f<=bw);signal=np.zeros(len(f),dtype=bool);signal[k-1:k+2]=True
    if not np.all(inband[signal]):raise ValueError('Fundamental main lobe extends outside analysis band.')
    nd=inband&~signal;ps=float(np.sum(power[signal]));pn=float(np.sum(power[nd]))
    if ps<=0 or pn<=0:raise ValueError('Signal or residual power is not positive.')
    report={'SNDR_dB':float(10*np.log10(ps/pn)),'signal_rms_V':float(np.sqrt(ps)),
      'inband_noise_plus_distortion_rms_V':float(np.sqrt(pn)),'DC_V':dc,'record_mean_V':dc,'hann_weighted_DC_V':float(np.sum(y*w)/np.sum(w)),'NFFT':n,'fs_Hz':fs,
      'bandwidth_Hz':bw,'input_Hz':k*fs/n,'bin_width_Hz':fs/n,'window':'periodic Hann',
      'signal_bins':np.flatnonzero(signal).tolist(),'noise_distortion_bins':np.flatnonzero(nd).tolist(),
      'harmonics_removed_from_denominator':False,'intrinsic_transient_noise_enabled':False,
      'definition':'10log10(sum power in fundamental bins k-1:k+1 / sum power in 0<f<=20kHz excluding only those fundamental bins); no unweighted mean subtraction before Hann; FFT DC excluded; harmonics and spurs stay in denominator.',
      'analysis_revision':'hann_no_unweighted_mean_v2',
      'units':'Decoder output V; SNDR is invariant to constant decoder gain.'}
    return report,np.column_stack([f,power,10*np.log10(np.maximum(power,1e-300))])

def main():
    p=argparse.ArgumentParser();p.add_argument('--job',type=Path,required=True)
    p.add_argument('--noisefmax',type=float,default=0);p.add_argument('--noisefmin',type=float,default=625);p.add_argument('--noiseseed',type=int,default=20260922)
    p.add_argument('--timeout',type=int,default=172800)
    p.add_argument('--model-override',type=Path);p.add_argument('--variant-label',default='original_transistor_DUT')
    a=p.parse_args();job=a.job.resolve();job.mkdir(parents=True,exist_ok=False)
    noisy=bool(a.noisefmax)
    # Nested jobs can share the basename long_sndr. Isolate by the full path.
    rawroot=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')/(job.name+'_'+hashlib.sha256(str(job).encode()).hexdigest()[:12])
    state={'status':'running','started_utc':datetime.datetime.utcnow().isoformat()+'Z','coordinator_pid':os.getpid(),
      'scratch_root':str(rawroot),'NFFT':NFFT,'warmup_cycles':WARMUP,'total_cycles':NFFT+WARMUP,
      'fs_Hz':FS,'input_Hz':FIN,'input_differential_peak_V':.4,'bandwidth_Hz':BW,
      'stop_s':1e-6+(NFFT+WARMUP)/FS,'timeout_s':a.timeout,'profile':'ngspice_match',
      'reltol':1e-4,'maxstep_s':1e-9,'cmin_F':0,'transient_noise_enabled':noisy,
      'noise_configuration':{'noisefmax_Hz':a.noisefmax,'noisefmin_Hz':a.noisefmin,'seed':a.noiseseed,'scale':1} if noisy else None,
      'scope':('Device transient-noise SNDR, one seed and finite noise bandwidth; convergence/statistical signoff remains open.' if noisy else 'First deterministic transistor-level in-band SNDR measurement; device noise and numerical convergence remain separate checks.')}
    state['variant_label']=a.variant_label
    state['model_override']=str(a.model_override.resolve()) if a.model_override else None
    hashes={}
    for rel in ['project/full_sdm/sdm3.spi','project/spectre/models/sky130_sdm_tt.scs','project/spectre/scripts/run_spectre.py','project/spectre/scripts/run_sndr.py','project/spectre/scripts/psf_ascii.py']:
        f=ROOT/rel;hashes[rel]=hashlib.sha256(f.read_bytes()).hexdigest();dest=job/'source_snapshot'/f.name;dest.parent.mkdir(exist_ok=True);shutil.copyfile(str(f),str(dest))
    if a.model_override:
        f=a.model_override.resolve();hashes[str(f)]=hashlib.sha256(f.read_bytes()).hexdigest();shutil.copyfile(str(f),str(job/'source_snapshot/variant_model.scs'))
    write_json(job/'source_hashes.json',hashes);write_json(job/'status.json',state)
    command=[sys.executable,str(HERE/'scripts/run_spectre.py'),'--case','full','--profile','ngspice_match',
      '--cycles',str(NFFT+WARMUP),'--warmup',str(WARMUP),'--fin',str(FIN),'--amplitude','.4','--corner','tt',
      '--output','strobe','--threads','2','--relref','sigglobal','--cmin','0','--maxiters','20','--timeout',str(a.timeout)]
    if noisy:command+=['--noisefmax',str(a.noisefmax),'--noisefmin',str(a.noisefmin),'--noiseseed',str(a.noiseseed)]
    if a.model_override:command+=['--model-override',str(a.model_override.resolve())]
    env=os.environ.copy();env['SDM_RUN_ROOT']=str(rawroot)
    with (job/'launcher.log').open('w') as log:
        proc=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,env=env)
        state['worker_pid']=proc.pid;write_json(job/'status.json',state)
        while proc.poll() is None:
            found=list(rawroot.glob('*/run_metadata.json'))
            if found:
                try:
                    m=json.loads(found[0].read_text());state['run']=m['run'];state['spectre_pid']=m.get('spectre_pid');state['simulation_status']=m['status']
                except ValueError:pass
            state['updated_utc']=datetime.datetime.utcnow().isoformat()+'Z';write_json(job/'status.json',state);time.sleep(20)
    state['worker_returncode']=proc.returncode
    found=list(rawroot.glob('*/run_metadata.json'))
    if not found:
        state['status']='launch_failed';write_json(job/'status.json',state);raise RuntimeError('No simulation metadata.')
    if len(found)!=1:
        state['status']='ambiguous_result_directory';write_json(job/'status.json',state);raise RuntimeError('More than one physical run in the isolated job directory.')
    m=json.loads(found[0].read_text());run=Path(m['run']);state['run']=str(run);state['spectre_pid']=m.get('spectre_pid')
    if m['arguments'].get('model_override')!=state['model_override']:
        state['status']='wrong_variant_metadata';write_json(job/'status.json',state);raise RuntimeError('Run metadata belongs to a different DUT variant.')
    for name in ['run_metadata.json','metrics.json','codes.csv','input.scs','models.scs','spectre.log']:
        if (run/name).exists():shutil.copyfile(str(run/name),str(job/name))
    if proc.returncode!=0 or m.get('returncode')!=0:
        state['status']='simulation_failed';write_json(job/'status.json',state);return
    try:
        codes=np.loadtxt(str(run/'codes.csv'),delimiter=',',skiprows=1)
        if codes.ndim!=2 or len(codes)!=NFFT:raise ValueError('Expected exactly %d post-warmup samples, got %s'%(NFFT,codes.shape))
        if np.max(abs(np.diff(codes[:,0])-1/FS))>1e-6/FS:raise ValueError('Nonuniform or missing samples.')
        if not np.all((codes[:,1]>=0)&(codes[:,1]<=7)&(codes[:,1]==np.round(codes[:,1]))):raise ValueError('Invalid 3-bit codes.')
        y=.8*(2*codes[:,1]/7-1)
        result,spec=spectrum(y);metrics=json.loads((run/'metrics.json').read_text())
        result.update(simulation_elapsed_s=m['elapsed_s'],simulation_status=m['status'],diagnostics=m.get('diagnostics',[]),
          variant_label=a.variant_label,model_override=state['model_override'],
          code_checks={k:metrics.get(k) for k in ['rail_valid_fraction','binary_consistency_fraction','thermometer_monotonic_fraction']},
          numerical_accuracy_validated=False,measured_SNDR_at_least_100dB=bool(result['SNDR_dB']>=100),
          intrinsic_transient_noise_enabled=noisy,noise_configuration=state['noise_configuration'],
          full_noise_inclusive_100dB_target_verified=False)
        np.savetxt(str(job/'fft_spectrum.csv'),spec,delimiter=',',header='frequency_Hz,power_V2_per_bin,power_dBV2_per_bin',comments='')
        write_json(job/'SNDR.json',result)
        # Keep harmonics in SNDR; also report their buckets for module attribution.
        power=spec[:,1];ps=sum(power[BIN-1:BIN+2]);harm={};hbins=[]
        for order in [2,3,4]:
            bins=np.arange(order*BIN-1,order*BIN+2);ph=float(sum(power[bins]));hbins+=list(bins)
            harm[str(order)]={'frequency_Hz':order*FIN,'rms_V':float(np.sqrt(ph)),'dBc':float(10*np.log10(ph/ps))}
        remaining=np.setdiff1d(np.arange(1,int(BW*NFFT/FS)+1),[BIN-1,BIN,BIN+1]+hbins)
        result['harmonic_buckets']=harm;result['nonharmonic_residual_rms_V']=float(np.sqrt(sum(power[remaining])))
        write_json(job/'SNDR.json',result)
        noise_note=('开启器件 transient noise；noisefmax=%.6g Hz，noisefmin=%.6g Hz，seed=%d；单种子结果，噪声带宽尚待收敛验证'%(a.noisefmax,a.noisefmin,a.noiseseed)) if noisy else '普通 deterministic tran，不含器件热噪声和闪烁噪声'
        (job/'SNDR_REPORT.md').write_text('# 完整 SDM 的带内 SNDR\n\n测得 **%.3f dB**（%s）。\n\n'%(result['SNDR_dB'],noise_note)+
          'fs=5.12 MHz；fin=4375 Hz；输入差分峰值=0.4 V；分析带宽=20 kHz；丢弃 1024 周期后保留 8192 点；周期 Hann 窗。\n\n'+
          '信号 RMS=%.9g V；带内噪声加失真 RMS=%.9g V。所有带内谐波保留在分母。\n\n'%(result['signal_rms_V'],result['inband_noise_plus_distortion_rms_V'])+
          '仿真状态：%s。数值精度、噪声带宽与统计收敛尚未签核，不能将本数值直接视为最终性能。详见 SNDR.json 和 spectre.log。\n'%m['status'],encoding='utf-8')
        for raw in (run/'psf').glob('tran*.tran'):shutil.copyfile(str(raw),str(job/raw.name))
        state['status']='SNDR_computed';state['SNDR_dB']=result['SNDR_dB']
    except Exception as e:
        state['status']='postprocess_failed';state['error']=repr(e);write_json(job/'status.json',state);raise
    state['finished_utc']=datetime.datetime.utcnow().isoformat()+'Z';write_json(job/'status.json',state)
    print(json.dumps(state,indent=2),flush=True)

if __name__=='__main__':main()
