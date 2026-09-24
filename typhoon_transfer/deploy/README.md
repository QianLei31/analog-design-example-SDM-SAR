# SKY130 三阶 3-bit SDM：Typhoon 独立 Spectre 工程

服务器目录：`/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz`。
本机源工程：`E:/analog_Design/sdm_100dB_20kHz/full_sdm`。
迁移日期：2026-09-22。

这是独立 SSH / batch Spectre 工程。未创建 Virtuoso schematic/ADE cellview；现有 Virtuoso 会话、其他工程、系统 PDK 和用户启动文件均不需要修改。

## 目录

```text
SKY130_SDM_100dB_20kHz/
  pdk/sky130/continuous/             原始 continuous 模型
  pdk/sky130/pdk/sky130A/            原始 open_pdks/ngspice PDK
  pdk/analog-arena/                 原始评测工具与网表指南
  project/full_sdm/                 已修正 SDM 的原始网表、代码、配置、说明
  project/matlab/                   系统模型与 lowpower_model.mat
  project/reference_tasks/          原始参考电路及许可证
  project/reference_ngspice/        最终 320 周期的紧凑参考结果
  project/spectre/env.sh            独立 Spectre 环境
  project/spectre/run.sh            仿真入口
  project/spectre/scripts/          转换、重建、仿真及结果审计
  project/spectre/models/           五个工艺角的 Spectre 原生语法投影
  project/spectre/results/          持久保存的运行记录、审计结果及采样 CSV
  project/spectre/runs -> /tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz
  manifests/                       原始文件清单、传输 SHA256 验证
```

原始迁移共 960 个文件，57,053,586 bytes，逐文件 SHA256 校验通过。没有迁移历史候选版本的大体积原始波形或 Windows 可执行程序。原始 PDK、DUT 不做原位修改。

源网表 SHA256：

- `sdm3.spi`: `0c86bb88ac579218a4dd3af60d936fc400a6739a5ecf46252541ee0fe1489e23`
- `sdm3_fast.spi`: `07cfb8f8a84106c338533ddea781677f7b7cbf8dc6d975a4e0f4b832376fa178`

## 使用

```bash
cd /project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
bash project/spectre/run.sh ota
bash project/spectre/run.sh ota --corner ss
bash project/spectre/run.sh smoke
bash project/spectre/run.sh audit
```

`smoke` 重复已完成且零错误、零警告的短瞬态配置：TT、16 个复位后周期、丢弃前 4 周期、`cmin=0`、2 个 APS 线程。此配置沿用原 ngspice 的 reltol / vabstol / iabstol，并将最大步长由原来的 4 ns 缩小为 1 ns。实际耗时 145.16 s；12 个保留采样码全部满足电平、温度计码单调性、二进制编码一致性检查。短测试不能作为 SNDR 或精度签核。

自定义配置示例（收紧设置可能不收敛，先跑短仿真）：

```bash
bash project/spectre/run.sh custom --case full --profile reference \
  --cycles 16 --warmup 4 --output strobe --threads 2 \
  --relref sigglobal --cmin 0 --timeout 600
```

原始电路重建及模型投影：

```bash
bash project/spectre/run.sh rebuild
```

重建使用原始 `build_sdm.py` / `compile_models.py` 的独立适配副本，以 `model_targets.json` 替代仅加载 MAT 所需的 SciPy。服务器原始文件不修改；重建后的两个 DUT 网表已验证与源文件一致（仅统一文本换行符）。服务器需要 Python 3.6+ 和 NumPy，已具备。

## 仿真范围与精度设置

已实际调用 `/eda/cadence/SPECTRE211/tools/bin/spectre`，版本 **21.1.0.612.isr15**，APS license 可用。每次运行快照保存 input.scs、models.scs、模型 hash、参数、Spectre 日志、PSF ASCII、耗时与状态。原始波形放在 `/tmp/simcds/qianl21/`，紧凑结果放在持久 project 下；服务器清理 `/tmp` 会删除原始波形，关键运行请单独归档。

完整 DUT 为 1244 个 MOS、246 个 MIM 实例及 33 个电阻；包含三级 OTA/CMFB 积分器、自举开关、7 个比较器、MOS DWA/逻辑/时钟。测试台独立电源、输入和主时钟使用仿真源。fs=5.12 MHz，输入 20 kHz，差分峰值 0.4 V，VDD=1.8 V，VCM=0.9 V。不存在用行为积分器或行为量化器替代 DUT 的情况。

下表的 reltol 是 **Spectre 日志中的有效值**。该安装版本的 conservative 会把 options 中 reltol 乘 0.1；liberal 乘 10。`settings_requested` 与 `settings_effective_from_log` 分别记录输入及实际生效设置。

| 配置 | 有效 reltol | vabstol | iabstol | maxstep | errpreset / 方法 |
|---|---:|---:|---:|---:|---|
| ngspice_match | 1e-4 | 100 nV | 1 pA | 1 ns | moderate / gear2only |
| tran_precise | 1e-5 | 100 nV | 1 pA | 0.5 ns | moderate / gear2only |
| baseline | 1e-5 | 100 nV | 1 pA | 1 ns | conservative / gear2only |
| precision | 1e-6 | 1 nV | 100 fA | 1 ns | conservative / gear2only |
| reference | 1e-7 | 100 pV | 10 fA | 0.5 ns | conservative / gear2only |
| trapcheck | 1e-7 | 100 pV | 10 fA | 0.5 ns | conservative / traponly |

这些是可复现的候选设置，不代表已证明的误差界。`state_*`、`--robust`、`--reset-aligned` 是诊断选项；robust 会触发求解器 LTE 忽略/放宽，不能据此提升精度结论。默认复位与原 ngspice 测试台一致：1 us 开始下降，1.001 us 释放；只有显式 `--reset-aligned` 才改变测试台复位时刻。

`strobe` 在求解器内强制以 Ts=195.3125 ns、起始偏移 145 ns 保存采样点，提取时排除额外起终点。它限制的是保存数据，求解器内部仍采用自适应步长。若需检查开关边沿、相位重叠或平均功耗，使用 `--output all`；稀疏 strobe 数据不能用于开关功耗积分。

## 模型适配与验证边界

该原始 PDK 面向 ngspice，直接用 Spectre 读取会出现表达式语法错误。因此另行生成 Spectre 原生语法文件，保留原 PDK：

- 复用已验证的 39 个显式模型 bin，保留 BSIM4 4.5 及器件物理参数。
- MOS 长度、宽度、周长、扩散面积显式换算 SI 单位，不依赖全局 scale。
- 保留 MOS 拓扑、W/nf、MIM 电容表达式和几何参数。
- 五个 deterministic corner 分别生成；AGAUSS 仅在 MC 已关闭时取名义零值。
- 此投影 **不支持 Monte Carlo / mismatch**，也不是 foundry 认证 Spectre 模型。

OTA1 在 17 pF/端负载下：TT 的 A0=70.855318 dB、UGB=12.834877 MHz、PM=47.482859°、CM=0.899924349 V、功耗=0.323824836 mW；与原 ngspice 对应值高度一致。五角 DC/AC 均完成。该结果验证了 OTA 的模型/单位适配，并不能代替完整 SDM 的瞬态精度验证。

完整电路的 ngspice_match 瞬态（cmin=0）完成 16 周期 / stop=4.125 us，耗时 145.16 s，零错误、零警告。另一次 precision 瞬态（cmin=1 aF）也完成同样时长，耗时 596.02 s，但有 SPECTRE-16780 警告；两次运行的 12 个保留输出码相同。第二次结果不能视为严格高精度参考。其他更严格配置出现内部节点 LTE / minstep 收敛问题。实际各次结果、是否使用 cmin、是否超时、有效容限、有效输出码数量见 `project/spectre/results/validation_summary.json`。

**当前不宣称完整 SDM 高精度 tran 已签核，也不宣称 100 dB SNDR 达标。** 短启动测试不足以计算 20 kHz 带内 SNDR；普通 deterministic tran 不包含器件热噪声、1/f 噪声、失配。尚未启动长 FFT / transient-noise 签核运行。

许可证随 PDK 与 reference_tasks 保留。Spectre 参数说明来自当前安装版 `spectre -h tran/options/bsim4`，保存在 `project/spectre/docs/`。
