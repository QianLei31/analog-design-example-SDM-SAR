# 完整 SDM SNDR 长仿真启动记录

已于 2026-09-22 10:22:27 UTC 在 Typhoon 启动独立 Spectre/APS 长瞬态。
Coordinator PID=5461，Spectre PID=5551（均为启动时记录）。已检查 Spectre 进入 tran 分析。

任务目录：
`/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/results/sndr_8k_20260922T102227Z`

- 实际完整晶体管电路、SKY130 TT、fs=5.12 MHz。
- 输入差分峰值 0.4 V，fin=4375 Hz，对应 8192 点 FFT 的第 7 格，满足相干采样。
- 总计 9216 周期：先丢弃 1024 周期，然后保留 8192 点。
- tran stop=1.801 ms，FFT 记录长 1.6 ms，频率分辨率 625 Hz。
- 20 kHz 带内 SNDR，周期 Hann 窗，基波第 6–8 格作为信号；其余正频率带内格点为噪声加失真，谐波不剔除。
- reltol=1e-4，vabstol=100 nV，iabstol=1 pA，maxstep=1 ns，gear2only，cmin=0，2 个 APS 线程。
- 单次超时上限 48 小时。依据此前服务器吞吐量粗估约 18–24 小时，实际取决于收敛和负载。

脚本结束后自动生成 `SNDR.json`（明确数值）、`SNDR_REPORT.md`、`fft_spectrum.csv`、`codes.csv`，保存实际模型、网表和日志。如果仿真失败则标记 `simulation_failed`，不会伪造 SNDR。实时状态为任务目录下 `status.json`；当前任务指针为上层目录的 `latest_sndr_job.txt`。

FFT 提取已经用已知 -80 dBc 的带内二次谐波校验，结果为 80.000000 dB；带外相干测试音不计入分母。

本次是普通 deterministic tran，包含量化行为和电路失真，不包含器件随机热噪声、闪烁噪声或失配。数值精度对照另有运行；本次 SNDR 数值不自动等同于完整的含噪声 100 dB 性能签核。
