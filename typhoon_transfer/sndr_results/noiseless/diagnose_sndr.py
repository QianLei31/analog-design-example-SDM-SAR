from pathlib import Path
import json,numpy as np
P=Path(__file__).resolve().parent
d=np.loadtxt(P/'codes.csv',delimiter=',',skiprows=1);y=.8*(2*d[:,1]/7-1)
N=len(y);fs=5.12e6;k=7;w=.5-.5*np.cos(2*np.pi*np.arange(N)/N);f=np.fft.rfftfreq(N,1/fs)
def analyze(v):
 z=np.fft.rfft(v*w);p=abs(z)**2/(N*np.sum(w*w));p[1:-1]*=2
 sig=np.arange(k-1,k+2);band=np.arange(1,33);nd=np.setdiff1d(band,sig);ps=sum(p[sig]);pn=sum(p[nd]);harm={};hb=[]
 for j in [2,3,4]:
  ix=np.arange(j*k-1,j*k+2);ph=sum(p[ix]);hb+=list(ix)
  harm[str(j)]={'frequency_Hz':j*k*fs/N,'rms_uV':float(np.sqrt(ph)*1e6),'dBc':float(10*np.log10(ph/ps)),'fraction_total_ND':float(ph/pn)}
 rest=np.setdiff1d(nd,hb);pr=sum(p[rest]);ph=sum(p[hb])
 return {'SNDR_dB':float(10*np.log10(ps/pn)),'ND_rms_uV':float(np.sqrt(pn)*1e6),'signal_rms_V':float(np.sqrt(ps)),
  'harmonics':harm,'THD_dB':float(10*np.log10(ph/ps)),'nonharmonic_residual_rms_uV':float(np.sqrt(pr)*1e6),
  'SNR_excluding_harmonic_bins_dB':float(10*np.log10(ps/pr)),'bin1_rms_uV':float(np.sqrt(p[1])*1e6),
  'largest_residual_bins':[{'Hz':float(f[i]),'dBc':float(10*np.log10(p[i]/ps))} for i in sorted(rest,key=lambda i:p[i],reverse=True)[:8]]},p
res={'record_mean_uV':float(y.mean()*1e6),'hann_weighted_DC_uV':float(np.sum(w*y)/sum(w)*1e6)}
for name,v in [('old_unweighted_mean_removed',y-y.mean()),('raw_periodic_hann',y),('weighted_DC_removed',y-np.sum(w*y)/sum(w))]:
 res[name],power=analyze(v)
 if name=='raw_periodic_hann':np.savetxt(P/'fft_no_mean_subtraction.csv',np.c_[f,power],delimiter=',',header='frequency_Hz,power_V2_per_bin',comments='')
# Independent ideal loop, same coefficients/quantizer and sample input.
root=P.parents[1]
ab=json.loads((root/'deploy/project/spectre/model_targets.json').read_text())['ABCD'];ab=np.array(ab)
vunit=.8/7
def ideal(n,warmup,tone_bin):
 t0=d[0,0]-1024/fs;u=.4*np.sin(2*np.pi*(tone_bin*fs/n)*(t0+np.arange(n+warmup)/fs))/vunit
 x=np.zeros(3);out=[];peak=np.zeros(3)
 for z in u:
  q=np.clip(2*np.floor(.5*(ab[3,:3]@x+z))+1,-7,7);x=ab[:3,:3]@x+ab[:3,3]*z+ab[:3,4]*q
  out.append(q*vunit);peak=np.maximum(peak,abs(x*vunit))
 return np.array(out[-n:]),peak
v,peak=ideal(N,1024,7);res['ideal_same_record'],_=analyze(v);res['ideal_state_peak_V']=peak.tolist()
# Fixed-frequency direct harmonic fit to lowpass-weighted raw code stream.
b=np.column_stack([np.ones(N)]+[q for j in range(1,5) for q in [np.sin(2*np.pi*j*k*np.arange(N)/N),np.cos(2*np.pi*j*k*np.arange(N)/N)]])
coef=np.linalg.lstsq(b*w[:,None],y*w,rcond=None)[0];amplitudes=[float(np.hypot(*coef[1+2*j:3+2*j])) for j in range(4)]
res['weighted_harmonic_fit_peak_V']=amplitudes;res['weighted_harmonic_fit_DC_uV']=float(coef[0]*1e6)
(P/'SNDR_DIAGNOSIS.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
