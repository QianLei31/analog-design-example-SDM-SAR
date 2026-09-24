#!/usr/bin/env python3
"""Project-local standalone Spectre/APS runner. Python 3.6+ and numpy.

Raw runs live in /tmp/simcds/qianl21. Project files and summaries are persistent.
"""
from pathlib import Path
import argparse,datetime,hashlib,json,os,re,shutil,subprocess,time
from psf_ascii import read_psf
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
HERE=ROOT/'project/spectre'
BIN=os.environ.get('SPECTRE_BIN','/eda/cadence/SPECTRE211/tools/bin/spectre')
RUNROOT=Path(os.environ.get('SDM_RUN_ROOT','/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz'))
PROFILES={
 'tran_precise':dict(reltol=1e-5,vabstol=1e-7,iabstol=1e-12,maxstep=.5e-9,errpreset='moderate',method='gear2only',lteratio=1),
 'ngspice_match':dict(reltol=1e-4,vabstol=1e-7,iabstol=1e-12,maxstep=1e-9,errpreset='moderate',method='gear2only',lteratio=3.5),
 'baseline':dict(reltol=1e-4,vabstol=1e-7,iabstol=1e-12,maxstep=1e-9,errpreset='conservative',method='gear2only',lteratio=1),
 'state_precision':dict(reltol=1e-7,vabstol=1e-9,iabstol=1e-13,maxstep=1e-9,errpreset='liberal',method='gear2only',lteratio=1),
 'state_reference':dict(reltol=1e-8,vabstol=1e-10,iabstol=1e-14,maxstep=.5e-9,errpreset='liberal',method='gear2only',lteratio=1),
 'debug':dict(reltol=1e-4,vabstol=1e-8,iabstol=1e-12,maxstep=2e-9,errpreset='moderate',method='gear2only',lteratio=3.5),
 'precision':dict(reltol=1e-5,vabstol=1e-9,iabstol=1e-13,maxstep=1e-9,errpreset='conservative',method='gear2only',lteratio=1),
 'reference':dict(reltol=1e-6,vabstol=1e-10,iabstol=1e-14,maxstep=.5e-9,errpreset='conservative',method='gear2only',lteratio=1),
 'trapcheck':dict(reltol=1e-6,vabstol=1e-10,iabstol=1e-14,maxstep=.5e-9,errpreset='conservative',method='traponly',lteratio=1)}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--case',choices=['ota','full'],default='full');p.add_argument('--profile',choices=sorted(PROFILES),default='ngspice_match')
    p.add_argument('--corner',choices=['tt','ss','ff','sf','fs'],default='tt')
    p.add_argument('--cycles',type=int,default=16);p.add_argument('--fin',type=float,default=20000)
    p.add_argument('--amplitude',type=float,default=.4);p.add_argument('--threads',type=int,default=2)
    p.add_argument('--output',choices=['all','strobe'],default='strobe');p.add_argument('--warmup',type=int,default=4)
    p.add_argument('--stop-after',type=float,help='Optional transient stop time for compatibility debugging.')
    p.add_argument('--maxiters',type=int,default=20)
    p.add_argument('--method',choices=['gear2only','traponly','trapgear2'])
    p.add_argument('--classic',action='store_true')
    p.add_argument('--timeout',type=int,default=1800)
    p.add_argument('--relref',choices=['alllocal','sigglobal','pointlocal','allglobal'],default='sigglobal')
    p.add_argument('--cmin',type=float,default=0)
    p.add_argument('--robust',action='store_true',help='Enable documented discontinuity detection and numeric pivoting.')
    p.add_argument('--reset-aligned',action='store_true',help='Release reset in the quiet interval before phi1 rises.')
    p.add_argument('--noisefmax',type=float,default=0,help='Nonzero value enables device transient noise, Hz.')
    p.add_argument('--noisefmin',type=float,default=625,help='Lower corner of colored transient-noise spectrum, Hz.')
    p.add_argument('--noiseseed',type=int,default=20260922)
    p.add_argument('--model-override',type=Path,help='Explicit counterfactual DUT/model file; original model remains untouched.')
    a=p.parse_args();cfg=json.loads((ROOT/'project/full_sdm/config.json').read_text());pr=dict(PROFILES[a.profile])
    if a.case=='full' and not (a.cycles>0 and 0<=a.warmup<a.cycles):p.error('Require cycles > warmup >= 0.')
    if a.noisefmax and not (0<a.noisefmin<a.noisefmax and a.noiseseed>0):p.error('Require 0 < noisefmin < noisefmax and a positive seed.')
    if a.method:pr['method']=a.method
    tag=datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%S%fZ')+'_'+a.case+'_'+a.corner+'_'+a.profile+'_'+str(a.cycles)
    run=RUNROOT/tag;run.mkdir(parents=True,exist_ok=False)
    model=a.model_override.resolve() if a.model_override else HERE/'models'/('sky130_sdm_'+a.corner+'.scs');assert model.exists(),model
    if a.model_override:a.model_override=str(model)
    shutil.copyfile(str(model),str(run/'models.scs'))
    options='simulatorOptions options reltol={reltol:.12g} vabstol={vabstol:.12g} iabstol={iabstol:.12g} temp=27 tnom=27 gmin=1e-12'.format(**pr)+' cmin=%.12g'%a.cmin
    if a.robust:options+=' discontinuity=robust tran_pivot_check=yes pivotdc=yes pivrel=0.1'
    deck='simulator lang=spectre\ninclude "models.scs"\n'+options+'\n'
    deck+='vddsrc (vdd 0) vsource dc=1.8\nvcmsrc (vcm 0) vsource dc=0.9\n'
    fs=cfg['fs_Hz'];ts=1/fs
    if a.case=='ota':
        deck+='vipsrc (ip 0) vsource dc=0.9 mag=0.5\nvinsrc (im 0) vsource dc=0.9 mag=0.5 phase=180\n'
        deck+='irefsrc (vdd iref) isource dc=35u\nxota (0 iref vdd im ip vcm on op) ota1\nclp (op 0) capacitor c=17p\ncln (on 0) capacitor c=17p\n'
        deck+='dcOp dc\nac ac start=1 stop=1G dec=80\nsave op on iref vddsrc:p\n'
    else:
        deck+='vpsrc (vp 0) vsource dc=1.3\nvnsrc (vn 0) vsource dc=0.5\n'
        deck+='vipsrc (vip 0) vsource type=sine dc=0.9 ampl=%.12g freq=%.12g\n'%(a.amplitude/2,a.fin)
        deck+='vinsrc (vin 0) vsource type=sine dc=0.9 ampl=%.12g freq=%.12g sinephase=180\n'%(a.amplitude/2,a.fin)
        for j,i in enumerate(cfg['IREF_uA'],1):deck+='iref%d (vdd iref%d) isource dc=%.12g\n'%(j,j,i*1e-6)
        deck+='vclksrc (clk 0) vsource type=pulse val0=0 val1=1.8 delay=2n rise=500p fall=500p width=%.15g period=%.15g\n'%(ts/2-.5e-9,ts)
        reset_end=6*ts+5e-9 if a.reset_aligned else 1.001e-6
        deck+='vrstsrc (rst 0) vsource type=pwl wave=[0 1.8 %.15g 1.8 %.15g 0]\n'%(reset_end-1e-9,reset_end)
        pins='vdd 0 vcm vp vn vip vin iref1 iref2 iref3 clk rst b2 b1 b0 '+' '.join('q%d'%j for j in range(1,8))+' x1p x1n x2p x2n x3p x3n'
        deck+='xdut ('+pins+') sdm3\n'
        stop=a.stop_after if a.stop_after else reset_end-1e-9+a.cycles*ts
        tran='tran tran stop=%.15g errpreset=%s method=%s relref=%s lteratio=%.12g maxstep=%.12g maxiters=%d'%(stop,pr['errpreset'],pr['method'],a.relref,pr['lteratio'],pr['maxstep'],a.maxiters)
        if a.noisefmax:tran+=' noisefmax=%.12g noisefmin=%.12g noiseseed=%d noisescale=1'%(a.noisefmax,a.noisefmin,a.noiseseed)
        if a.output=='strobe':tran+=' strobeperiod=%.15g strobedelay=145n strobeoutput=strobeonly'%ts
        deck+=tran+'\n'
        nodes=['vdd','vip','vin','clk','rst','x1p','x1n','x2p','x2n','x3p','x3n','b2','b1','b0']
        nodes+=['q%d'%j for j in range(1,8)]
        nodes+=['xdut.'+n for n in ['p1','p2','pq','ps','sum_p','sum_n']]+['xdut.d%d'%j for j in range(1,8)]
        deck+='save '+' '.join(nodes+['vddsrc:p','vpsrc:p','vnsrc:p','vcmsrc:p','vclksrc:p'])+'\n'
    deck+='saveOptions options save=selected\n'
    (run/'input.scs').write_text(deck)
    meta={'run':str(run),'case':a.case,'profile':a.profile,'settings_requested':pr,'arguments':vars(a),
      'source_netlist_sha256':cfg['netlist_sha256'],'adapter_sha256':hashlib.sha256((run/'models.scs').read_bytes()).hexdigest(),
      'status':'running','started_utc':datetime.datetime.utcnow().isoformat()+'Z','intrinsic_transient_noise_enabled':bool(a.noisefmax),
      'transient_noise':{'noisefmax_Hz':a.noisefmax,'noisefmin_Hz':a.noisefmin,'noiseseed':a.noiseseed,'noisescale':1} if a.noisefmax else None}
    status=run/'run_metadata.json';status.write_text(json.dumps(meta,indent=2))
    (HERE/'results').mkdir(exist_ok=True);(HERE/'results/latest_run.json').write_text(json.dumps(meta,indent=2))
    command=[BIN,'-64','input.scs']+([] if a.classic else ['+aps','+mt=%d'%a.threads])+['-format','psfascii','-raw','psf','+log','spectre.log']
    env=os.environ.copy();env.setdefault('LM_LICENSE_FILE','27000@QINQIONG');env['CDS_AUTO_64BIT']='ALL'
    start=time.monotonic()
    with (run/'console.log').open('w') as out:
        proc=subprocess.Popen(command,cwd=str(run),stdout=out,stderr=subprocess.STDOUT,env=env,start_new_session=True)
        meta['spectre_pid']=proc.pid;status.write_text(json.dumps(meta,indent=2))
        try:rc=proc.wait(timeout=a.timeout)
        except subprocess.TimeoutExpired:
            import signal
            os.killpg(proc.pid,signal.SIGTERM);proc.wait();rc=124
    meta.update(elapsed_s=time.monotonic()-start,returncode=rc,status='complete' if rc==0 else 'failed')
    log=(run/'spectre.log').read_text(errors='replace')
    block=log.split('Important parameter values:')[-1] if 'Important parameter values:' in log else ''
    meta['settings_effective_from_log']={}
    for key in ['reltol','abstol(V)','abstol(I)','maxstep','errpreset','method','relref','cmin','lteratio','lteminstep','noisefmax','noisefmin','noiseseed','noisescale']:
        match=re.search(r'^\s*'+re.escape(key)+r'\s*=\s*(.+)$',block,re.M)
        if match:meta['settings_effective_from_log'][key]=match.group(1).strip()
    meta['diagnostics']=[l.strip()[:500] for l in log.splitlines() if 'ERROR (' in l or 'WARNING (' in l]
    if meta['diagnostics']:meta['status']='review_diagnostics' if rc==0 else 'failed'
    status.write_text(json.dumps(meta,indent=2));(HERE/'results'/('run_'+tag+'.json')).write_text(json.dumps(meta,indent=2))
    if rc:
        print(json.dumps(meta,indent=2));raise SystemExit(rc)
    if a.case=='ota':
        dc=read_psf(run/'psf/dcOp.dc');ac=read_psf(run/'psf/ac.ac')
        f=ac.get('freq',ac.get('frequency'));g=ac['op']-ac['on'];db=20*np.log10(abs(g));phase=np.unwrap(np.angle(g))*180/np.pi
        ix=np.where((db[:-1]>0)&(db[1:]<=0))[0][0];q=db[ix]/(db[ix]-db[ix+1])
        metrics={'A0_dB':float(db[0]),'UGB_MHz':float(10**((1-q)*np.log10(f[ix])+q*np.log10(f[ix+1]))/1e6),
          'PM_deg':float(180+(1-q)*phase[ix]+q*phase[ix+1]),'CM_V':float((dc['op'][0]+dc['on'][0])/2),
          'power_mW':float(-1.8*dc['vddsrc:p'][0]*1e3)}
    else:
        raw=next((run/'psf').glob('tran*.tran'))
        d=read_psf(raw);t=d['time'];mask=t>reset_end+a.warmup*ts
        if a.output=='all':
            edge=np.where((d['xdut.p2'][:-1]<.9)&(d['xdut.p2'][1:]>=.9))[0]+1
            at=t[edge]+20e-9;at=at[(at>reset_end+a.warmup*ts)&(at<t[-1])]
        else:
            # Spectre also writes initial/final endpoints; these are not clock samples.
            grid=(t-145e-9)/ts
            at=t[mask & (abs(grid-np.round(grid))<1e-7)]
        names=['vip','vin','x1p','x1n','x2p','x2n','x3p','x3n','b2','b1','b0']+['q%d'%j for j in range(1,8)]
        vals={k:np.interp(at,t,d[k]) for k in names}
        code=(vals['b2']>.9).astype(int)*4+(vals['b1']>.9).astype(int)*2+(vals['b0']>.9).astype(int)
        therm=np.array([vals['q%d'%j] for j in range(1,8)]).T
        state=np.array([vals['x%dp'%j]-vals['x%dn'%j] for j in range(1,4)]).T
        cm=np.array([(vals['x%dp'%j]+vals['x%dn'%j])/2 for j in range(1,4)]).T
        if not len(code):
            (run/'metrics.json').write_text(json.dumps({'status':'no_retained_samples','output_points':len(t),'warmup_cycles':a.warmup},indent=2))
            print('Simulation completed; no retained samples after requested warmup.');return
        metrics={'output_points':len(t),'retained_code_samples':len(code),'code_range':[int(min(code)),int(max(code))],
          'rail_valid_fraction':float(np.mean(np.all((therm<.18)|(therm>1.62),axis=1))),
          'binary_consistency_fraction':float(np.mean(code==np.sum(therm>.9,axis=1))),
          'thermometer_monotonic_fraction':float(np.mean(np.all(np.diff((therm>.9).astype(int),axis=1)<=0,axis=1))),
          'sampled_state_peak_V':np.max(abs(state),axis=0).tolist(),'sampled_CM_mean_V':np.mean(cm,axis=0).tolist(),
          'output_mode':a.output,'intrinsic_noise_included':bool(a.noisefmax)}
        if a.output=='all' and np.count_nonzero(mask)>1:
            metrics['VDD_power_mW']=float(np.trapz((-d['vdd']*d['vddsrc:p'])[mask],t[mask])/(t[mask][-1]-t[mask][0])*1e3)
        np.savetxt(str(run/'codes.csv'),np.column_stack([at,code,vals['vip']-vals['vin'],state,cm]),delimiter=',',header='time_s,code,input_V,x1_V,x2_V,x3_V,cm1_V,cm2_V,cm3_V',comments='')
    metrics['elapsed_s']=meta['elapsed_s'];metrics['run']=str(run)
    metrics['precision_validated']=False
    (run/'metrics.json').write_text(json.dumps(metrics,indent=2));(HERE/'results'/('metrics_'+tag+'.json')).write_text(json.dumps(metrics,indent=2))
    print(json.dumps(metrics,indent=2))

if __name__=='__main__':main()
