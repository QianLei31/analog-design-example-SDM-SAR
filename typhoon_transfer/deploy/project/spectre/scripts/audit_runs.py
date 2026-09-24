#!/usr/bin/env python3
"""Read-only raw-run audit. Retain only actual clock strobes, not PSF endpoints."""
from pathlib import Path
import json,os,re,datetime,itertools
import numpy as np
from psf_ascii import read_psf

ROOT=Path(__file__).resolve().parents[3]
HERE=ROOT/'project/spectre'
BASE=Path(os.environ.get('SDM_RUN_ROOT','/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz'))
TS=1/5.12e6
records=[];waveforms={}
for folder in sorted(BASE.glob('*')):
    path=folder/'run_metadata.json'
    if not path.exists():continue
    m=json.loads(path.read_text());a=m['arguments']
    r={'tag':folder.name,'case':m['case'],'status':m['status'],'elapsed_s':m.get('elapsed_s'),
       'returncode':m.get('returncode'),'arguments':a,'raw_run':str(folder)}
    log=(folder/'spectre.log').read_text(errors='replace') if (folder/'spectre.log').exists() else ''
    r['lte_relaxation_reported']='SPECTRE-16780' in log or 'SPECTRE-16578' in log
    r['minstep_recovery_reported']='Disaster recovery algorithm' in log
    block=log.split('Important parameter values:')[-1] if 'Important parameter values:' in log else ''
    r['effective_settings']={}
    for k in ['reltol','abstol(V)','abstol(I)','maxstep','errpreset','method','relref','cmin','lteratio']:
        match=re.search(r'^\s*'+re.escape(k)+r'\s*=\s*(.+)$',block,re.M)
        if match:r['effective_settings'][k]=match.group(1).strip()
    if m['case']=='ota' and (folder/'metrics.json').exists():r['metrics']=json.loads((folder/'metrics.json').read_text())
    if m['case']=='full' and m.get('returncode')==0 and a.get('output')=='strobe':
        d=read_psf(next((folder/'psf').glob('tran*.tran')));t=d['time']
        release=6*TS+5e-9 if a.get('reset_aligned') else 1.001e-6
        grid=(t-145e-9)/TS
        keep=(t>release+a['warmup']*TS)&(abs(grid-np.round(grid))<1e-7)
        q=np.column_stack([d['q%d'%j][keep] for j in range(1,8)])
        codes=sum((d['b%d'%j][keep]>.9).astype(int)*2**j for j in range(3))
        x=np.column_stack([d['x%dp'%j][keep]-d['x%dn'%j][keep] for j in range(1,4)])
        cm=np.column_stack([(d['x%dp'%j][keep]+d['x%dn'%j][keep])/2 for j in range(1,4)])
        r['corrected_samples']={'count':int(sum(keep)),'all_codes_rail_valid':bool(np.all((q<.18)|(q>1.62))),
          'binary_matches_thermometer':bool(np.all(codes==np.sum(q>.9,axis=1))),
          'thermometer_monotonic':bool(np.all(np.diff((q>.9).astype(int),axis=1)<=0)),
          'sampled_state_peak_V':np.max(abs(x),axis=0).tolist() if len(x) else [],
          'sampled_CM_mean_V':np.mean(cm,axis=0).tolist() if len(cm) else [],
          'first_sample_s':float(t[keep][0]) if sum(keep) else None,'last_sample_s':float(t[keep][-1]) if sum(keep) else None}
        arr=np.column_stack([t[keep],codes,x,cm]);waveforms[folder.name]=(arr,a)
        target=HERE/'results'/('codes_audited_'+folder.name+'.csv')
        np.savetxt(str(target),arr,delimiter=',',header='time_s,code,x1_V,x2_V,x3_V,cm1_V,cm2_V,cm3_V',comments='')
    records.append(r)
comparisons=[]
for (ka,(xa,aa)),(kb,(xb,ab)) in itertools.combinations(waveforms.items(),2):
    if len(xa)!=len(xb) or not len(xa) or np.max(abs(xa[:,0]-xb[:,0]))>1e-15:continue
    if any(aa.get(k)!=ab.get(k) for k in ['fin','amplitude','corner']):continue
    if bool(aa.get('reset_aligned'))!=bool(ab.get('reset_aligned')):continue
    comparisons.append({'a':ka,'b':kb,'samples':len(xa),'codes_equal_fraction':float(np.mean(xa[:,1]==xb[:,1])),
      'max_abs_state_difference_V':np.max(abs(xa[:,2:5]-xb[:,2:5]),axis=0).tolist(),
      'note':'Pointwise differences can grow after different quantizer decisions; not an SNDR or formal accuracy bound.'})
report={'generated_utc':datetime.datetime.utcnow().isoformat()+'Z','runs':records,'comparisons':comparisons,
 'precision_signoff':False,'SNDR_100dB_verified':False,'intrinsic_transient_noise_enabled':False,
 'scope':'Short deterministic transistor-level transfer validation; no long FFT/noise/PVT transient signoff.'}
(HERE/'results/validation_summary.json').write_text(json.dumps(report,indent=2))
print(json.dumps({'runs':len(records),'completed_full':len(waveforms),'comparisons':comparisons,'precision_signoff':False},indent=2))
