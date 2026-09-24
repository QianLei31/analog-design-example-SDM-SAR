from pathlib import Path
import json
import numpy as np
from scipy.signal import firwin,freqz
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve().parent
raw=np.genfromtxt(HERE/'samples.csv',delimiter=',',names=True,deletechars='')
fs=5.12e6;fin=4375.;ts=1/fs;t=raw['time'];grid=(t-145e-9)/ts
valid=(t>1.001e-6)&(abs(grid-np.round(grid))<1e-6)
d=raw[valid];t=d['time'];active=t>1.001e-6+1024*ts
x=np.column_stack([d['x%dp'%j]-d['x%dn'%j] for j in range(1,4)])
cm=np.column_stack([(d['x%dp'%j]+d['x%dn'%j])/2 for j in range(1,4)])
q=np.column_stack([d['q%d'%j] for j in range(1,8)])
dac=np.column_stack([d['xdut.d%d'%j] for j in range(1,8)])
binary=(d['b2']>.9).astype(int)*4+(d['b1']>.9).astype(int)*2+(d['b0']>.9).astype(int)
count=np.sum(q>.9,axis=1);decoded=.8*(2*binary/7-1);vin=d['vip']-d['vin']
filt=firwin(1025,20000,fs=fs,window='hamming');smooth=np.convolve(decoded,filt,mode='same');trim=512
safe=active.copy();safe[:trim]=False;safe[-trim:]=False
basis=np.column_stack([np.sin(2*np.pi*fin*t[safe]),np.cos(2*np.pi*fin*t[safe]),np.ones(sum(safe))])
fit=np.linalg.lstsq(basis,smooth[safe],rcond=None)[0]
_,h=freqz(filt,worN=np.array([2*np.pi*fin/fs]));amp=float(np.hypot(fit[0],fit[1])/abs(h[0]))
metrics={'snapshot_utc':json.loads((HERE/'snapshot_metadata.json').read_text())['snapshot_utc'],
 'last_saved_time_us':float(t[-1]*1e6),'valid_post_reset_samples':len(t),'retained_post_warmup_samples':int(sum(active)),
 'input_peak_V':float(np.max(abs(vin[active]))),'input_max_error_vs_source_V':float(np.max(abs(vin-.4*np.sin(2*np.pi*fin*t)))),
 'code_histogram':np.bincount(binary[active],minlength=8).tolist(),
 'invalid_thermometer_rows':int(np.sum(np.any((q[active]>=.18)&(q[active]<=1.62),axis=1))),
 'nonmonotonic_thermometer_rows':int(np.sum(np.any(np.diff((q[active]>.9).astype(int),axis=1)>0,axis=1))),
 'binary_thermometer_mismatches':int(np.sum(binary[active]!=count[active])),
 'invalid_DAC_rows':int(np.sum(np.any((dac[active]>=.18)&(dac[active]<=1.62),axis=1))),
 'DAC_population_vs_quantizer_mismatches':int(np.sum(np.sum(dac[active]>.9,axis=1)!=count[active])),
 'sampled_state_min_V':np.min(x[active],axis=0).tolist(),'sampled_state_max_V':np.max(x[active],axis=0).tolist(),
 'sampled_CM_mean_V':np.mean(cm[active],axis=0).tolist(),'sampled_CM_min_V':np.min(cm[active],axis=0).tolist(),'sampled_CM_max_V':np.max(cm[active],axis=0).tolist(),
 'sampled_single_ended_state_min_V':[float(np.min(np.r_[d['x%dp'%j][active],d['x%dn'%j][active]])) for j in range(1,4)],
 'sampled_single_ended_state_max_V':[float(np.max(np.r_[d['x%dp'%j][active],d['x%dn'%j][active]])) for j in range(1,4)],
 'output_fundamental_estimate_peak_V':amp,'output_fundamental_gain_estimate':amp/.4,
 'output_fundamental_phase_estimate_deg':float(np.arctan2(fit[1],fit[0])*180/np.pi),
 'output_fundamental_DC_estimate_V':float(fit[2]),
 'LPF_display_fir_taps':1025,'LPF_display_cutoff_Hz':20000,'LPF_edge_samples_excluded':512,
 'scope':'Once-per-clock strobe samples. Filter/fit only visual and gross gain checks, not SNDR. Cannot assess within-cycle settling, glitches, clock overlap or bootstrap device stress.'}
start=t[active][0]
metrics['state_peak_per_complete_input_period_V']=[]
while start+1/fin<=t[-1]:
 mask=(t>=start)&(t<start+1/fin);metrics['state_peak_per_complete_input_period_V'].append(np.max(abs(x[mask]),axis=0).tolist());start+=1/fin
(HERE/'waveform_metrics.json').write_text(json.dumps(metrics,indent=2))
print(json.dumps(metrics,indent=2))

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelsize':10,'legend.fontsize':9})
fig,axs=plt.subplots(4,1,figsize=(11,10),layout='constrained')
colors=['#126A8A','#C66132','#6656A3']
u=t*1e6
axs[0].plot(u[active],vin[active],color='#222222',lw=1.7,label='Differential input')
axs[0].plot(u[safe],smooth[safe],color=colors[0],lw=1.3,ls='--',label='Decoded output, 20 kHz display LPF')
axs[0].set(ylabel='Signal (V)',title='a   Input tracking (filtered output edges omitted)');axs[0].legend(loc='lower left',ncol=2)
for k in range(3):axs[1].plot(u[active],x[active,k],color=colors[k],lw=.55,alpha=.85,label='Integrator %d'%(k+1))
axs[1].set(ylabel='Differential state (V)',title='b   Three integrator states at the sampling instant');axs[1].legend(loc='upper right',ncol=3)
for k in range(3):axs[2].plot(u[active],cm[active,k],color=colors[k],lw=.6,alpha=.85,label='CM%d'%(k+1))
axs[2].axhline(.9,color='#555555',ls='--',lw=.8);axs[2].set(ylabel='Common mode (V)',title='c   Output common modes');axs[2].legend(loc='upper right',ncol=3)
zoom=np.arange(len(t))>=len(t)-64
axs[3].step(u[zoom],binary[zoom],where='mid',color=colors[0],lw=1.2,label='3-bit output code')
axs[3].plot(u[zoom],np.sum(dac[zoom]>.9,axis=1),'o',ms=2.5,color=colors[1],label='DAC selected-element count')
axs[3].set(ylabel='Code / count',xlabel='Simulation time (us)',yticks=range(8),ylim=(-.4,7.4),title='d   Last 64 sampled codes and DAC counts');axs[3].legend(loc='upper right',ncol=2)
for ax in axs[:3]:ax.set_xlim(u[active][0],u[-1]);ax.set_xlabel('Simulation time (us)')
for ax in axs:ax.grid(alpha=.16);ax.set_axisbelow(True)
fig.suptitle('SKY130 SDM | live snapshot through %.1f us | fs = 5.12 MHz, fin = 4.375 kHz'%u[-1],fontsize=13)
fig.savefig(HERE/'waveform_check.png',dpi=165);fig.savefig(HERE/'waveform_check.svg');plt.close(fig)
