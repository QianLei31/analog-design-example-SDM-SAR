# 完整 SDM 的带内 SNDR

测得 **75.350 dB**（开启器件 transient noise；noisefmax=1e+09 Hz，noisefmin=625 Hz，seed=20260922；单种子结果，噪声带宽尚待收敛验证）。

fs=5.12 MHz；fin=4375 Hz；输入差分峰值=0.4 V；分析带宽=20 kHz；丢弃 1024 周期后保留 8192 点；周期 Hann 窗。

信号 RMS=0.282974651 V；带内噪声加失真 RMS=4.83332288e-05 V。所有带内谐波保留在分母。

仿真状态：complete。数值精度、噪声带宽与统计收敛尚未签核，不能将本数值直接视为最终性能。详见 SNDR.json 和 spectre.log。

FFT 复核更正：取消 Hann 加窗前的非加权均值扣除，与原 MATLAB 测量一致。旧值 74.86081 dB，更正为 75.35003 dB；原结果保留为 *.before_fft_correction。这只重算已有码流，不修改电路或仿真。
