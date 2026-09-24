from pathlib import Path
import json,numpy as np
P=Path(__file__).resolve().parent;root=P.parent
files={'real':root/'sndr_results/noiseless/codes.csv','ideal_ota1':P/'ideal_ota1_codes.csv','ideal_all_otas':P/'ideal_all_otas_codes.csv'}
out={}
for name,f in files.items():
 d=np.loadtxt(f,delimiter=',',skiprows=1);cm=d[:,6:9];x=d[:,3:6]
 out[name]={'samples':len(d),'state_peak_V':np.max(abs(x),axis=0).tolist(),
  'CM_mean_V':cm.mean(axis=0).tolist(),'CM_min_V':cm.min(axis=0).tolist(),'CM_max_V':cm.max(axis=0).tolist(),'CM_pp_mV':(np.ptp(cm,axis=0)*1e3).tolist()}
cfg=json.loads((root.parent/'full_sdm/config.json').read_text());ci=np.array(cfg['integrator_capacitances_pF']['Ci']);cs=np.array(cfg['integrator_capacitances_pF']['Cs']);target=np.array(cfg['integrator_coefficients'])
out['capacitor_coefficients']={'Cs_over_Ci':(cs/ci).tolist(),'target':target.tolist(),'excess_percent':((cs/ci/target-1)*100).tolist(),
 'note':'Geometric charge-transfer coefficient; does not account for other capacitances, switching or finite settling. Same physical values retained during idealization.'}
out['A0_real_VV']=float(10**(70.855318196/20));out['A0_ideal_VV']=1e6
out['reference_current_uA']=35;out['OTA1_total_supply_current_uA']=.323824835572/1.8*1000
out['input_pair_each_WL_um2']=979.2*6;out['p_load_each_WL_um2']=913.92*4.9
out['gain_related_example']={'state_diff_V':.15,'real_input_diff_uV_linear_DC_estimate':.15/out['A0_real_VV']*1e6,'ideal_input_diff_uV':.15,
 'note':'Static relation vout/A only; not a measured dynamic input error or direct input-referred converter noise.'}
(P/'OTA_DIFFERENCES.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
