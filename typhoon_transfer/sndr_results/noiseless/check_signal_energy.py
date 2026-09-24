from pathlib import Path
import json,numpy as np
P=Path(__file__).resolve().parent
d=np.loadtxt(P/'codes.csv',delimiter=',',skiprows=1)
n=len(d);fs=5.12e6;f0=4375;k=7;t=d[:,0];y=.8*(2*d[:,1]/7-1);u=d[:,2]
w=.5-.5*np.cos(2*np.pi*np.arange(n)/n)
def ps(v):
 z=np.fft.rfft(v*w);p=abs(z)**2/(n*np.sum(w*w));p[1:-1]*=2;return z,p
zu,pu=ps(u);zy,py=ps(y);sig=slice(k-1,k+2)
Au=2*abs(zu[k])/sum(w);Ay=2*abs(zy[k])/sum(w)
b=np.column_stack([np.ones(n)]+[q for order in range(1,5) for q in [np.sin(2*np.pi*order*f0*t),np.cos(2*np.pi*order*f0*t)]])
c=np.linalg.lstsq(b*w[:,None],y*w,rcond=None)[0]
fitamp=np.hypot(c[1],c[2]);input_power=sum(pu[sig]);output_power=sum(py[sig]);power_theory=.4**2/2
r={'N':n,'fs_Hz':fs,'fin_Hz':f0,'cycles_in_record':f0*n/fs,'record_duration_s':n/fs,
 'signal_bins_zero_based':[6,7,8],'signal_frequencies_Hz':[6*fs/n,7*fs/n,8*fs/n],
 'hann_coherent_gain':float(sum(w)/n),'hann_mean_square':float(sum(w*w)/n),'hann_ENBW_bins':float(n*sum(w*w)/sum(w)**2),
 'input_theory_peak_V':.4,'input_theory_rms_V':float(.4/np.sqrt(2)),'input_theory_mean_square_V2':power_theory,
 'input_record_rms_V':float(np.sqrt(np.mean(u*u))),'input_fft_fundamental_power_V2':float(input_power),
 'input_fft_power_ratio_to_theory':float(input_power/power_theory),'input_fft_three_bin_power_V2':pu[sig].tolist(),
 'output_fft_three_bin_power_V2':py[sig].tolist(),'output_fft_fundamental_power_V2':float(output_power),
 'output_fft_fundamental_rms_V':float(np.sqrt(output_power)),'output_equivalent_sine_peak_V':float(np.sqrt(2*output_power)),
 'output_central_bin_amplitude_peak_V':float(Ay),'input_central_bin_amplitude_peak_V':float(Au),
 'output_weighted_harmonic_fit_fundamental_peak_V':float(fitamp),
 'fundamental_amplitude_gain':float(np.sqrt(output_power/input_power)),
 'fundamental_gain_dB':float(10*np.log10(output_power/input_power)),
 'output_fundamental_energy_V2s':float(output_power*n/fs),
 'input_expected_energy_V2s':float(power_theory*n/fs),
 'output_total_fft_power_V2':float(sum(py)),
 'output_window_weighted_time_mean_square_V2':float(sum((y*w)**2)/sum(w*w)),
 'parseval_relative_error':float(abs(sum(py)-sum((y*w)**2)/sum(w*w))/(sum((y*w)**2)/sum(w*w))),
 'output_raw_time_mean_square_V2':float(np.mean(y*y)),
 'output_raw_time_rms_V':float(np.sqrt(np.mean(y*y))),
 'output_central_bin_dBc_vs_three_bin_signal':float(10*np.log10(py[k]/output_power)),
 'notes':'V^2 is mean-square voltage, not watts without a load impedance. Weighted Parseval uses the same Hann weighting; full code-stream RMS also includes out-of-band quantization energy.'}
assert abs(input_power/power_theory-1)<1e-8
assert r['parseval_relative_error']<1e-12
assert abs(fitamp-r['output_equivalent_sine_peak_V'])/fitamp<1e-4
(P/'SIGNAL_ENERGY_CHECK.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
