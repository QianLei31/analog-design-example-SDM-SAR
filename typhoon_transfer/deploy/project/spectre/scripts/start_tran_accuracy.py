#!/usr/bin/env python3
"""One background experiment: three controlled full-DUT transient comparisons."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,shutil,subprocess,sys,time
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
HERE=ROOT/'project/spectre'
RAW=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')
BASE=dict(reltol=1e-4,vabstol=1e-7,iabstol=1e-12,maxstep=1e-9,errpreset='moderate',method='gear2only',lteratio=3.5)
CASES=[('baseline',dict(BASE)),('half_step',dict(BASE,maxstep=.5e-9)),('tight_tolerance',dict(BASE,maxstep=.5e-9,reltol=1e-5))]

def write_json(path,data):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(data,indent=2));os.replace(str(tmp),str(path))

def metadata(folder):
    found=list(folder.glob('*/run_metadata.json'))
    if not found:return None
    try:return json.loads(found[0].read_text())
    except (ValueError,OSError):return None

def compare(a,b):
    if a.shape!=b.shape or len(a)==0 or np.max(abs(a[:,0]-b[:,0]))>1e-15:
        return {'comparable':False,'reason':'Sampling grids or sample counts differ.'}
    delta=a[:,2:5]-b[:,2:5];different=np.flatnonzero(a[:,1]!=b[:,1]);prefix=int(different[0]) if len(different) else len(a)
    return {'comparable':True,'samples':len(a),'code_equal_fraction':float(np.mean(a[:,1]==b[:,1])),
      'first_different_code_time_s':float(a[different[0],0]) if len(different) else None,
      'max_abs_state_difference_V':np.max(abs(delta),axis=0).tolist(),
      'rms_state_difference_V':np.sqrt(np.mean(delta**2,axis=0)).tolist(),
      'max_abs_common_mode_difference_V':np.max(abs(a[:,5:8]-b[:,5:8]),axis=0).tolist(),
      'identical_code_prefix_samples':prefix,
      'max_abs_state_difference_in_identical_code_prefix_V':np.max(abs(delta[:prefix]),axis=0).tolist() if prefix else None}

def finish(batch,state):
    from psf_ascii import read_psf
    waves={};retained={};ts=1/5.12e6
    for name,pr in CASES:
        m=metadata(Path(state['stages'][name]['scratch']));state['stages'][name]['result']=m
        if not m:continue
        run=Path(m['run']);dest=batch/name;dest.mkdir(exist_ok=True)
        for f in ['run_metadata.json','metrics.json','codes.csv','input.scs','models.scs','spectre.log']:
            if (run/f).exists():shutil.copyfile(str(run/f),str(dest/f))
        if m.get('returncode')!=0:continue
        raw=next((run/'psf').glob('tran*.tran'));shutil.copyfile(str(raw),str(dest/raw.name))
        d=read_psf(raw);t=d['time'];grid=(t-145e-9)/ts
        mask=(t>1.001e-6)&(abs(grid-np.round(grid))<1e-7)
        code=sum((d['b%d'%j][mask]>.9).astype(int)*2**j for j in range(3))
        x=np.column_stack([d['x%dp'%j][mask]-d['x%dn'%j][mask] for j in range(1,4)])
        cm=np.column_stack([(d['x%dp'%j][mask]+d['x%dn'%j][mask])/2 for j in range(1,4)])
        arr=np.column_stack([t[mask],code,x,cm]);waves[name]=arr;retained[name]=arr[arr[:,0]>1.001e-6+64*ts]
        np.savetxt(str(dest/'all_clock_samples.csv'),arr,delimiter=',',header='time_s,code,x1_V,x2_V,x3_V,cm1_V,cm2_V,cm3_V',comments='')
    comparisons={}
    for a,b in [('baseline','half_step'),('half_step','tight_tolerance'),('baseline','tight_tolerance')]:
        if a in waves and b in waves:
            comparisons[a+'__'+b]={'all_post_reset':compare(waves[a],waves[b]),'after_warmup':compare(retained[a],retained[b])}
    results=[s.get('result') or {} for s in state['stages'].values()]
    state['status']='completed_for_review' if all(r.get('returncode')==0 for r in results) else 'incomplete_simulation_failure'
    state['finished_utc']=datetime.datetime.utcnow().isoformat()+'Z'
    report={'comparisons':comparisons,'all_three_completed':len(waves)==3,
      'all_three_without_logged_warnings':len(waves)==3 and all(r.get('status')=='complete' for r in results),
      'precision_signoff':False,'SNDR_100dB_verified':False,
      'interpretation':'Compare step refinement and tolerance refinement independently. Check LTE/minstep diagnostics before accepting a reference. Quantizer decisions can make long trajectories diverge; code equality or one short FFT does not establish 100 dB accuracy.',
      'scope':'Deterministic full transistor-level numerical convergence experiment, 320 cycles with 64 warmup, not thermal-noise or long-record SNDR verification.'}
    write_json(batch/'comparison.json',report);write_json(batch/'batch_status.json',state)
    lines=['# Spectre tran 精度对照结果','',state['status'],'',
      '| 组别 | reltol（有效） | maxstep | 状态 | 耗时/s |','|---|---:|---:|---|---:|']
    for name,pr in CASES:
        m=state['stages'][name].get('result') or {}
        lines.append('| %s | %g | %g s | %s | %s |'%(name,pr['reltol'],pr['maxstep'],m.get('status','missing'),m.get('elapsed_s','')))
    lines+=['','每组 320 周期，启动后丢弃 64 周期；cmin=0，相同模型、电路、输入与复位。',
      'comparison.json 包含采样码、三个积分器状态、共模的差值，以及首次输出码分歧前的误差。',
      '出现 LTE 放宽的运行不能直接作为严格参考；本报告不自动认定 100 dB SNDR 或高精度验证通过。',
      '零警告不等于误差为零，需要结合两次逐级收紧的差值及应用误差预算评估。','']
    (batch/'REPORT.md').write_text('\n'.join(lines),encoding='utf-8')

def main():
    p=argparse.ArgumentParser();p.add_argument('--batch',type=Path,required=True);p.add_argument('--worker',choices=[c[0] for c in CASES]);a=p.parse_args()
    batch=a.batch.resolve();tag=batch.name
    if a.worker:
        expected=json.loads((batch/'source_hashes.json').read_text())
        for rel,sha in expected.items():
            assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==sha,'Source changed: '+rel
        os.environ['SDM_RUN_ROOT']=str(RAW/tag/a.worker)
        import run_spectre
        run_spectre.PROFILES['accuracy_'+a.worker]=dict(CASES)[a.worker]
        sys.argv=['run_spectre.py','--case','full','--profile','accuracy_'+a.worker,'--cycles','320','--warmup','64',
          '--fin','20000','--amplitude','.4','--corner','tt','--output','strobe','--threads','2',
          '--relref','sigglobal','--cmin','0','--maxiters','20','--timeout','43200']
        run_spectre.main();return
    batch.mkdir(parents=True,exist_ok=False)
    hashes={}
    for rel in ['project/full_sdm/sdm3.spi','project/spectre/models/sky130_sdm_tt.scs','project/spectre/scripts/run_spectre.py','project/spectre/scripts/psf_ascii.py','project/spectre/scripts/start_tran_accuracy.py']:
        f=ROOT/rel;hashes[rel]=hashlib.sha256(f.read_bytes()).hexdigest()
        dest=batch/'source_snapshot'/f.name;dest.parent.mkdir(exist_ok=True);shutil.copyfile(str(f),str(dest))
    write_json(batch/'source_hashes.json',hashes)
    state={'status':'running','started_utc':datetime.datetime.utcnow().isoformat()+'Z','coordinator_pid':os.getpid(),
      'batch':str(batch),'cycles':320,'warmup':64,'expected_retained_samples':256,'stop_s':63.5e-6,
      'threads_per_stage':2,'maximum_total_simulator_threads':6,'timeout_per_stage_s':43200,
      'automatic_early_stop_on_warnings':False,'stages':{}}
    workers=[]
    for name,pr in CASES:
        log=(batch/(name+'_launcher.log')).open('w')
        proc=subprocess.Popen([sys.executable,str(Path(__file__).resolve()),'--batch',str(batch),'--worker',name],stdout=log,stderr=subprocess.STDOUT)
        workers.append((name,proc,log));state['stages'][name]={'pid':proc.pid,'settings':pr,'scratch':str(RAW/tag/name),'status':'starting'}
    write_json(batch/'batch_status.json',state)
    print(json.dumps(state,indent=2),flush=True)
    while True:
        active=False
        for name,proc,log in workers:
            rc=proc.poll();active=active or rc is None
            s=state['stages'][name];s['worker_returncode']=rc;m=metadata(Path(s['scratch']))
            s['status']=m.get('status') if m else ('starting' if rc is None else 'worker_failed')
            if m:s['spectre_pid']=m.get('spectre_pid');s['run']=m['run']
        state['updated_utc']=datetime.datetime.utcnow().isoformat()+'Z';write_json(batch/'batch_status.json',state)
        if not active:break
        time.sleep(20)
    for name,proc,log in workers:log.close()
    try:finish(batch,state)
    except Exception as e:
        state['status']='postprocess_failed';state['postprocess_error']=repr(e);write_json(batch/'batch_status.json',state);raise
    print('Finished:',state['status'],flush=True)

if __name__=='__main__':main()
