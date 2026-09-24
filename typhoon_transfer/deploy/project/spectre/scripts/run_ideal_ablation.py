"""Three independent counterfactuals: smoke gate, then long SNDR and HD3."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,subprocess,sys,time,shutil
ROOT=Path(__file__).resolve().parents[3];HERE=ROOT/'project/spectre'
RAW=Path('/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz')
CASES=['ideal_ota1','ideal_all_otas','ideal_samplers','ideal_comparator_cores','ideal_feedback_switches','ideal_all_sc_switches','ideal_otas_and_sc','ideal_analog_chain']
def put(p,obj):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(obj,indent=2));os.replace(str(t),str(p))
def stamp():return datetime.datetime.utcnow().isoformat()+'Z'
def worker(batch,case):
 folder=batch/case;folder.mkdir();state={'status':'smoke_running','started_utc':stamp(),'worker_pid':os.getpid(),'case':case};status=folder/'stage_status.json';put(status,state)
 manifest=json.loads((batch/'manifest.json').read_text());model=Path(manifest['variants'][case]['file'])
 assert hashlib.sha256(model.read_bytes()).hexdigest()==manifest['variants'][case]['variant_sha256']
 env=os.environ.copy();env['SDM_RUN_ROOT']=str(RAW/batch.name/case/'smoke')
 command=[sys.executable,str(HERE/'scripts/run_spectre.py'),'--case','full','--profile','ngspice_match','--model-override',str(model),
  '--cycles','64','--warmup','16','--fin','20000','--amplitude','.4','--output','strobe','--threads','2','--relref','sigglobal','--maxiters','20','--timeout','3600']
 with (folder/'smoke_launcher.log').open('w') as log:
  p=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,env=env);state['runner_pid']=p.pid;put(status,state);rc=p.wait()
 found=list(Path(env['SDM_RUN_ROOT']).glob('*/run_metadata.json'))
 if not found:state.update(status='smoke_launch_failed',returncode=rc);put(status,state);return
 m=json.loads(found[0].read_text());run=Path(m['run']);state['smoke_run']=str(run);state['smoke_result']=m
 for name in ['input.scs','run_metadata.json','metrics.json','spectre.log']:
  if (run/name).exists():shutil.copyfile(str(run/name),str(folder/('smoke_'+name)))
 if rc!=0 or not (run/'metrics.json').exists():state.update(status='smoke_failed',returncode=rc);put(status,state);return
 metric=json.loads((run/'metrics.json').read_text());checks={
  'codes_valid':all(metric.get(k)==1 for k in ['rail_valid_fraction','binary_consistency_fraction','thermometer_monotonic_fraction']),
  'states_bounded':max(metric.get('sampled_state_peak_V',[float('inf')]))<.8,
  'common_mode_bounded':all(.7<x<1.1 for x in metric.get('sampled_CM_mean_V',[])),
  'enough_samples':metric.get('retained_code_samples',0)>=32}
 state['smoke_checks']=checks
 if not all(checks.values()):state['status']='smoke_functional_gate_failed';put(status,state);return
 for name,sha in manifest['runner_hashes'].items():
  if hashlib.sha256((HERE/'scripts'/name).read_bytes()).hexdigest()!=sha:
   state['status']='runner_changed_before_long_run';put(status,state);return
 state['status']='SNDR_running';state['long_started_utc']=stamp();put(status,state)
 command=[sys.executable,str(HERE/'scripts/run_sndr.py'),'--job',str(folder/'long_sndr'),'--model-override',str(model),'--variant-label',case,'--timeout','172800']
 with (folder/'SNDR_launcher.log').open('w') as log:
  p=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT);state['SNDR_coordinator_pid']=p.pid;put(status,state);rc=p.wait()
 result=folder/'long_sndr/SNDR.json';state['long_worker_returncode']=rc
 if result.exists():
  state['SNDR']=json.loads(result.read_text());state['status']='complete_for_attribution'
 else:state['status']='long_simulation_or_analysis_failed'
 state['finished_utc']=stamp();put(status,state)

def main():
 p=argparse.ArgumentParser();p.add_argument('--batch',type=Path,required=True);p.add_argument('--worker',choices=CASES);a=p.parse_args();batch=a.batch.resolve()
 if a.worker:
  try:worker(batch,a.worker)
  except Exception as e:
   folder=batch/a.worker;folder.mkdir(exist_ok=True);p=folder/'stage_status.json';s=json.loads(p.read_text()) if p.exists() else {};s.update(status='worker_exception',error=repr(e));put(p,s);raise
  return
 batch.mkdir(parents=True,exist_ok=False)
 assert json.loads((HERE/'ideal_variants/primitive_validation.json').read_text())['passed']
 assert json.loads((HERE/'ideal_variants/comparator_validation.json').read_text())['passed']
 variants=json.loads((HERE/'ideal_variants/manifest.json').read_text())
 # Freeze models per batch, leaving source variants and original netlist intact.
 for case in CASES:
  dest=batch/(case+'.scs');shutil.copyfile(variants[case]['file'],str(dest));variants[case]['file']=str(dest)
  for ahdl in variants[case].get('ahdl_files',[]):
   src=Path(ahdl['path']);target=batch/src.name
   assert hashlib.sha256(src.read_bytes()).hexdigest()==ahdl['sha256']
   if not target.exists():shutil.copyfile(str(src),str(target))
   dest.write_text(dest.read_text().replace(str(src),str(target)));ahdl['path']=str(target)
  variants[case]['variant_sha256']=hashlib.sha256(dest.read_bytes()).hexdigest()
 hashes={name:hashlib.sha256((HERE/'scripts'/name).read_bytes()).hexdigest() for name in ['run_spectre.py','run_sndr.py','psf_ascii.py']}
 baseline=HERE/'results/sndr_8k_20260922T102227Z/SNDR.json';b=json.loads(baseline.read_text())
 bd=json.loads((baseline.parent/'SNDR_DIAGNOSIS.json').read_text())['raw_periodic_hann']
 manifest={'variants':variants,'runner_hashes':hashes,'baseline_SNDR_dB':b['SNDR_dB'],'baseline_HD3_dBc':bd['harmonics']['3']['dBc'],
  'long_settings':'No device noise; TT; fs5.12MHz; fin4375Hz; 0.4V differential peak; 1024 warmup +8192 retained; Hann v2; reltol1e-4/maxstep1ns.',
  'interpretation':'Original compensated capacitor values retained. Replacements also change parasitic loading and closed-loop settling; counterfactuals do not isolate a unique transistor mechanism.'}
 put(batch/'manifest.json',manifest)
 state={'status':'running','started_utc':stamp(),'coordinator_pid':os.getpid(),'batch':str(batch),'stages':{}}
 children=[]
 for case in CASES:
  log=(batch/(case+'_worker.log')).open('w');proc=subprocess.Popen([sys.executable,str(Path(__file__).resolve()),'--batch',str(batch),'--worker',case],stdout=log,stderr=subprocess.STDOUT)
  children.append((case,proc,log));state['stages'][case]={'pid':proc.pid,'status':'starting'}
 put(batch/'batch_status.json',state);print(json.dumps(state,indent=2),flush=True)
 while True:
  active=False
  for case,proc,log in children:
   rc=proc.poll();active=active or rc is None;p=batch/case/'stage_status.json'
   if p.exists():
    try:state['stages'][case]=json.loads(p.read_text())
    except ValueError:pass
   state['stages'][case]['worker_returncode']=rc
  state['updated_utc']=stamp();put(batch/'batch_status.json',state)
  if not active:break
  time.sleep(20)
 for case,proc,log in children:log.close()
 state['status']='finished';state['finished_utc']=stamp();put(batch/'batch_status.json',state)
 rows=['# 理想模块替换对照','',
  '| 电路 | SNDR / dB | HD3 / dBc | 相对原电路 ΔSNDR | 状态 |',
  '|---|---:|---:|---:|---|',
  '| 原晶体管电路 | %.4f | %.4f | 0 | 完成 |'%(b['SNDR_dB'],manifest['baseline_HD3_dBc'])]
 for case in CASES:
  s=state['stages'][case];r=s.get('SNDR')
  if r:rows.append('| %s | %.4f | %.4f | %+.4f | %s |'%(case,r['SNDR_dB'],r['harmonic_buckets']['3']['dBc'],r['SNDR_dB']-b['SNDR_dB'],r['simulation_status']))
  else:rows.append('| %s | — | — | — | %s |'%(case,s['status']))
 rows+=['','所有组保留原电容值；OTA 理想化也改变建立系数、CMFB 和寄生负载。只作模块归因，不是原晶体管电路性能。需结合日志数值收敛判断。','']
 (batch/'COMPARISON.md').write_text('\n'.join(rows),encoding='utf-8')

if __name__=='__main__':main()
