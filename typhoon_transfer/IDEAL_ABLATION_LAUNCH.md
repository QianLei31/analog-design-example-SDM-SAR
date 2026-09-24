# 理想模块替换批次

**已被八组新批次替代：ideal_ablation_20260923T102514Z。旧批次长仿真结果索引存在目录重名问题，未采纳任何归因结果；运行文件保留。详见 IDEAL_ABLATION_8_LAUNCH.md。**

批次 `ideal_ablation_20260923T101016Z`，Typhoon 启动时间 2026-09-23 10:10:16 UTC，coordinator PID 22995（启动时记录）。

目录：`/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz/project/spectre/results/ideal_ablation_20260923T101016Z`。

三组：仅 ota1 理想化、三级 OTA 全部理想化、六个自举采样开关理想化。OTA 为差分增益 1e6 的无极点线性电压源模型，理想输出共模；采样器为 1 ohm / 1e12 ohm 的电压控制开关。原 PDK / 电路未修改。

各组先跑 64 周期、20 kHz 输入的功能检查，检查编码与状态有界。通过后自动跑与原电路 SNDR 相同的 4375 Hz / 0.4 V 输入、1024 周期启动 +8192 点 FFT 的无器件随机噪声长仿真。完成后自动生成 COMPARISON.md，比较 SNDR、三次谐波和其余残余。实时状态见 batch_status.json。

primitive_validation.json 证明 OTA 极性、增益、共模、参考电流端接与理想开关极性正确。启动时三个 Spectre 短仿真进程均存活，PID 为 23121 / 23122 / 23135。

所有电容保持原值；理想化会改变寄生负载、有限建立和共模反馈，因此结果用于模块组归因，不是单个器件机制的严格隔离。原来的带 transient noise 长仿真保持运行。
