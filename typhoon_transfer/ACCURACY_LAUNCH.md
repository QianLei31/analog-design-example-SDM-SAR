# Spectre tran 精度对照：启动记录

2026-09-22 10:02:34 UTC（Typhoon 本地 18:02:34）已通过独立 SSH / batch Spectre 启动。

批次：`accuracy_20260922T100234Z`。
远端持久目录：`/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/results/accuracy_20260922T100234Z`。
启动时 coordinator PID=2456；三个 Spectre PID 分别为 2634、2624、2711。这些仅为启动记录，不代表之后的实时状态。

| 组别 | 有效 reltol | maxstep | Spectre PID（启动时） |
|---|---:|---:|---:|
| baseline | 1e-4 | 1 ns | 2634 |
| half_step | 1e-4 | 0.5 ns | 2624 |
| tight_tolerance | 1e-5 | 0.5 ns | 2711 |

三组均使用原完整晶体管级 DUT、TT、fs=5.12 MHz、20 kHz 正弦、差分峰值 0.4 V、原复位时序。320 周期，stop=63.5 us，丢弃前 64 周期，保留 256 点。相同 moderate / gear2only、lteratio=3.5、vabstol=100 nV、iabstol=1 pA、cmin=0。每组 2 个 APS 线程，总计最多 6 个线程；并行运行，每组最多 12 小时。

原 PDK 与电路未修改。比较按两步分别改变 maxstep 和 reltol，避免同时改动多个数值选项而无法区分原因。脚本不会因为出现单个 LTE 警告而人工提前终止；求解器报错和时限仍会结束相应运行。

实时状态见批次目录下 `batch_status.json`，日志见各组 launcher.log / scratch 内 spectre.log。全部结束后自动生成 `comparison.json`、`REPORT.md`，并复制网表、模型、日志与短采样波形到持久目录。

自动比较：采样码一致率、首次码分歧时刻、三个积分器状态及共模的最大/RMS差值、首次码分歧前的状态误差。它记录数值收敛证据，不自动宣称精度签核通过。LTE/minstep 日志必须参与结果判读；当前运行也不等同于 100 dB SNDR 或 transient-noise 验证。

执行脚本：服务器 `project/spectre/scripts/start_tran_accuracy.py`。源文件 SHA256 和快照已存入批次目录。启动确认：三组均已进入 transient 分析，Spectre 进程存活。
