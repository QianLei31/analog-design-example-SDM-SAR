# 含器件 transient noise 的 SNDR 长仿真

启动：2026-09-22 16:47:04 UTC。Typhoon 独立 Spectre/APS，coordinator PID=1127，Spectre PID=1253（启动时记录）。

任务目录：
`/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/results/sndr_noise_8k_20260922T164704Z`

原无噪声任务 `sndr_8k_20260922T102227Z` 继续运行。本次新开进程和输出目录；原 PDK 与晶体管电路不变。

参数：fs=5.12 MHz，输入 4375 Hz / 0.4 V 差分峰值，TT / 27 C，先丢弃 1024 周期，再采集 8192 点，stop=1.801 ms，20 kHz 带内 SNDR，周期 Hann 窗，保留带内谐波作为失真。

噪声设置已在 Spectre 日志中确认：

```text
noisefmax = 1 GHz
noisefmin = 625 Hz
noiseseed = 20260922
noisescale = 1
```

39 个 BSIM4 模型均保留 fnoimod=1、tnoimod=1，包含模型定义的 MOS 闪烁/热噪声及电阻热噪声；没有用 noiseoff 屏蔽器件，也没有额外添加独立的 kT/C 源以免重复计入。开关器件噪声通过真实采样过程进入电容。

625 Hz 是 8192 点记录的频率分辨率，满足当前安装版文档对 1/noisefmin 与仿真时长的建议；按 Spectre 定义，625 Hz 以下噪声 PSD 被保持为常数，并不是把该频段设置为零。更低频的 1/f 形状、1 GHz 上限收敛和不同随机种子的统计变化尚未验证，单次结果不能当作最终噪声签核。

采用和无噪声组相同的基准容限 reltol=1e-4、vabstol=100 nV、iabstol=1 pA、gear2only、cmin=0，maxstep 请求值为 1 ns；transient noise 还有自身步长控制。每组 2 个 APS 线程；本组超时上限 96 小时。

16:48:00 UTC 核对：进程存活，已保存至 1.5121875 us，日志无错误或警告，噪声参数实际生效。尚未根据这段很短的启动过程推算全程耗时。

完成后自动生成 SNDR.json、SNDR_REPORT.md、fft_spectrum.csv、codes.csv。实时状态位于任务目录的 status.json；任务指针为上层的 latest_noise_sndr_job.txt。
