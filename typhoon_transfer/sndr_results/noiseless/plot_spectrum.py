"""Measured deterministic SDM spectrum; no smoothing or fabricated data.
Contract: quantify the dominant HD3 and show the complete Nyquist spectrum.
Archetype: quantitative grid, in-band hero plus full-band context.
Backend: Python/matplotlib. Export: PNG + editable SVG/PDF for on-screen review.
"""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT=Path(__file__).resolve().parent
data=np.loadtxt(ROOT/'fft_spectrum.csv',delimiter=',',skiprows=1)
report=json.loads((ROOT/'SNDR.json').read_text())
diagnosis=json.loads((ROOT/'SNDR_DIAGNOSIS.json').read_text())['raw_periodic_hann']
assert report['analysis_revision']=='hann_no_unweighted_mean_v2'
assert data.shape==(4097,3) and np.all(np.isfinite(data))
power=data[:,1];freq=data[:,0];signal=report['signal_rms_V']**2
dbc=10*np.log10(np.maximum(power/signal,1e-300))
font_manager.findfont('Microsoft YaHei',fallback_to_default=False)
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Microsoft YaHei','DejaVu Sans'],
 'svg.fonttype':'none','pdf.fonttype':42,'font.size':9,'axes.labelsize':9,
 'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.8,
 'legend.frameon':False,'axes.unicode_minus':False})
fig,axes=plt.subplots(2,1,figsize=(7.2,6.6),gridspec_kw={'height_ratios':[1.4,1]},layout='constrained')
blue='#176B87';red='#B74734';grey='#61666B'
ax=axes[0];ax.plot(freq[1:]/1e3,dbc[1:],color=blue,lw=1.0,marker='o',ms=2.3)
ax.set(xlim=(0,22.3),ylim=(-125,7),xlabel='频率 (kHz)',ylabel='功率 (dBc / FFT bin)',title='a  带内放大：三次谐波最突出')
ax.axvline(20,color=grey,ls='--',lw=.9);ax.text(20.3,-12,'20 kHz\n带宽边界',fontsize=8,color=grey)
ax.annotate('基波 4.375 kHz',xy=(4.375,dbc[7]),xytext=(6.2,-9),fontsize=9,arrowprops={'arrowstyle':'-','color':grey,'lw':.7})
placements={2:(6.4,-55),3:(11.6,-36),4:(16.1,-62)}
for order in [2,3,4]:
 k=order*7;h=diagnosis['harmonics'][str(order)];c=red if order==3 else grey
 ax.scatter([freq[k]/1e3],[dbc[k]],s=20,facecolors='white',edgecolors=c,zorder=5)
 ax.annotate('HD%d  %.2f dBc'%(order,h['dBc']),xy=(freq[k]/1e3,dbc[k]),xytext=placements[order],fontsize=8.5,color=c,
  arrowprops={'arrowstyle':'->','color':c,'lw':.8})
ax.text(.03,.04,'谐波标注：Hann 主瓣 3 格积分功率',transform=ax.transAxes,fontsize=8,color=grey)
ax=axes[1];ax.semilogx(freq[1:]/1e3,dbc[1:],color=blue,lw=.7)
ax.axvspan(freq[1]/1e3,20,color=blue,alpha=.07);ax.axvline(20,color=grey,ls='--',lw=.9)
ax.set(xlim=(.625,2560),ylim=(-145,7),xlabel='频率 (kHz，对数坐标)',ylabel='功率 (dBc / FFT bin)',title='b  全频段：0.625 kHz–2.56 MHz')
ax.set_xticks([1,10,20,100,1000,2560]);ax.set_xticklabels(['1','10','20','100','1000','2560'])
for ax in axes:ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True)
fig.suptitle('无器件随机噪声：20 kHz 带内 SNDR = %.2f dB'%report['SNDR_dB'],fontsize=12,fontweight='bold')
fig.supxlabel('fs = 5.12 MHz  |  输入峰值 = 0.4 V  |  N = 8192  |  Δf = 625 Hz  |  周期 Hann',fontsize=8)
fig.savefig(ROOT/'spectrum_noiseless.png',dpi=300)
fig.savefig(ROOT/'spectrum_noiseless.svg')
fig.savefig(ROOT/'spectrum_noiseless.pdf')
plt.close(fig)
qa={'claim':'The noiseless circuit spectrum has a strong third harmonic; SNDR is 75.20 dB under corrected FFT processing.',
 'source_rows':4097,'full_band_rows_drawn':4096,'excluded_rows':'DC row only, consistent with SNDR definition and log frequency axis.',
 'cropping':'Top panel zoom 0–22.3 kHz; lower panel displays every positive-frequency FFT bin to Nyquist.',
 'power_reference':'Sum of three fundamental bins; individual-bin fundamental maximum is below 0 dBc because Hann distributes power.',
 'harmonic_annotations':'Sum of center and adjacent bins, not just the single plotted peak.',
 'smoothing':'none','statistics':'One completed deterministic simulation; no statistical confidence interval or device transient noise.',
 'formats':['PNG','SVG','PDF'],'review':'On-screen diagnostic report, not journal submission; no journal dimensions claim.',
 'accepted_preflight_warnings':'TIFF not needed for requested on-screen preview. log10 is guarded with np.maximum(power/signal,1e-300).'}
(ROOT/'spectrum_QA.json').write_text(json.dumps(qa,indent=2))
print('SNDR',report['SNDR_dB'],'PNG',ROOT/'spectrum_noiseless.png')
