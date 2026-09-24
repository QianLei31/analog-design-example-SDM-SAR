# 八组理想模块替换仿真

2026-09-23 10:25:14 UTC 启动。批次：`ideal_ablation_20260923T102514Z`，coordinator PID 27356（启动时记录）。

目录：`/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/results/ideal_ablation_20260923T102514Z`。

| 组别 | 替换内容 | 启动时 Spectre PID |
|---|---|---:|
| ideal_ota1 | 第一级 OTA 及其 CMFB | 27755 |
| ideal_all_otas | 全部三级 OTA 及其 CMFB | 27686 |
| ideal_samplers | 六个自举采样器 | 27754 |
| ideal_comparator_cores | 七个比较器内核；真实参考梯、SR 锁存和编码器保留 | 27752 |
| ideal_feedback_switches | 第一级反馈参考路径的 28 个开关 | 27750 |
| ideal_all_sc_switches | 自举采样器 + 三级积分器与求和器中的全部模拟传输门 | 27749 |
| ideal_otas_and_sc | 全部 OTA + 全部上述模拟开关 | 27751 |
| ideal_analog_chain | 全部 OTA + 上述模拟开关 + 比较器内核 | 27753 |

即使在最后一组中，时钟发生器、DWA、SR 锁存器、编码器仍是晶体管电路，电容与参考梯保持原值。因此不是全行为模型。

每组先做 64 周期、20 kHz 输入的功能检查，通过编码一致性与状态有界检查后，自动进入 4375 Hz、0.4 V 差分峰值、1024 周期启动 +8192 点 FFT 的长仿真。所有组均不启用随机器件噪声，用于对照原无噪声 SNDR=75.201 dB。各组 2 个 APS 线程，8 组最多 16 个；原有噪声组 PID1253 确认继续运行。

OTA 模型为 Adiff=1e6、无极点、无摆率/削顶限制、理想共模；开关为 1 ohm / 1e12 ohm。比较器为时钟上升沿采样的理想判决，延迟 1 ns，输出边沿 100 ps，下降沿预充。实际 Spectre 单元测试验证了比较器极性、采样保持（评估期间输入反转不改变判决）与预充行为。

旧三组批次 `ideal_ablation_20260923T101016Z` 的短仿真均通过，但长仿真结果索引错误地共用了 long_sndr 目录。该批次已标记 superseded，未采纳其 SNDR；原始运行文件保留。新任务以完整任务路径 hash 隔离 scratch 目录，并在后处理检查 DUT 归属，八个未来长仿真目录经检查均不同。

启动复核：8 个进程存活、已保存瞬态数据、无 ERROR，模型路径逐组匹配，原始模型 SHA256 保持 `78a5a18604c109769365e26498a9ee572846a9393da4b8510cedce50e5116719`。

实时状态：batch_status.json；最终汇总：COMPARISON.md；每组 long_sndr/SNDR.json 含 SNDR、谐波桶和非谐波残余。模型、Verilog-A 文件和 hash 固定在批次目录内。

解释边界：替换会改变加载、共模反馈与有限建立效果。所有原补偿电容保留、不重新调参；对照用于定位模块组敏感性，不足以单独认定器件机制。
