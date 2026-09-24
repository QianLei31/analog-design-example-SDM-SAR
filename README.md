# agent-sdm

100 dB / 20 kHz 连续时间 Sigma-Delta Modulator（SDM）设计工作区 —— OTA 非理想因素仿真审阅。

本仓库用于**跨 Agent / 跨工具交接**：只存放**源代码与对话记录**，便于另一个 Agent（或另一台机器）
读懂设计并继续审阅。**所有仿真数据、结果文件均不入库**（见下方说明）。

## 仓库内容

| 路径 | 说明 |
|---|---|
| `ota-session.jsonl` | **完整 Agent 会话记录**（"OTA 非理想因素仿真审阅"），1.6 MB / 458 行 |
| `01_system_spec.md` … `07_repaired_lowpower_circuit.md` | 设计文档序列：系统指标 → 积分器需求 → MATLAB 建模结论 → 增益带宽 → 采样噪声 → 功耗优化 → 低功耗电路修正 |
| `integrator1_budget.py` / `.json` | 第一级积分器预算计算脚本与配置 |
| `matlab/` | MATLAB 建模脚本：`run_sdm_model.m`、`sdm_sc1_coeffs.m`、`sdm_simulate.m`、`sdm_nonideal.m`、`run_ota_realism_diagnosis.m`、`plot_sdm_results.m` 等 |
| `full_sdm/` | 全系统 SDM：SPICE 网表（`sdm3.spi`、`sdm3_fast.spi` 及各 revision 变体）、
运行控制脚本、`config.json` / `model_mapping.json` / `provenance.json` 配置 |
| `ota/` | OTA 电路级：候选网表（`candidates/*.spi`、`*.scs`）、Python 控制与绘图脚本 |
| `gm_nonlinearity/` | gm 非线性分析脚本与网表 |
| `chopper_ota/` | Chopper OTA 相关工作 |
| `typhoon_transfer/` | 迁移至 Typhoon 服务器（Cadence/Virtuoso）的脚本与配置 |

## 未包含的内容（有意排除）

本仓库**不含任何仿真数据与结果**，包括：

- 原始波形与状态数据：`*.dat`、`*.raw`、`*.tran`、`*.mat`、`*.fig`
- 扫描数据：`*.dc`、`*.csv`
- 运行日志与终端输出：`*.log`、`*console.txt`、`*.out`
- 结果元数据：`metrics.json`、`run_metadata.json`、`SNDR*.json`、`*_sweep.json` 等
- 所有 `results/` 目录下的内容
- 第三方工具：`ota/tools/`（ngspice 发行包）

如需复现这些数据，请在原始工作目录 `E:\analog_Design\sdm_100dB_20kHz\` 下
运行 `matlab/run_sdm_model.m`、`matlab/run_ota_realism_diagnosis.m`
以及各 `.spi` 网表对应的仿真命令重新生成。

## 关键结论速览

设计目标 100 dB SNDR @ 20 kHz 带宽。仓库内文档记录了从系统规格到电路级的完整推导链，
以及 OTA 有限增益/带宽/压摆率等非理想因素对 SNDR 的影响诊断。详见各 `0X_*.md`。

---

*生成时间：2026-09-24 · 环境：Windows / MATLAB / ngspice / Cadence Virtuoso*
