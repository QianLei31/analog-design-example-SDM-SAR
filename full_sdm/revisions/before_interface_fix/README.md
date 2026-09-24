# 常规 OTA 的三阶、3-bit 开关电容 SDM

**2026-09-21 追加仿真：** 已完成 320 周期完整晶体管瞬态，并发现无源求和器接入后量化阈值明显偏移（14 点中 6 点与名义判码不一致）。最新波形、功耗、积分系数与问题汇总见 [SIMULATION_REPORT.md](SIMULATION_REPORT.md)。当前版本尚不能按 100 dB 目标验收。

这是完整 ADC **调制器核心的前仿真电路初版**，目标为 20 kHz 信号带宽、带内 SNDR ≥100 dB。**尚未完成 100 dB 性能验收**。晶体管网表已实现闭环全部模块，短时功能检查与长记录精度验证必须区别对待。

## 电路在哪里

- `sdm3.spi`：设计依据，SKY130 PDK MOS、MIM 电容和线性电阻组成的完整层次网表。
- `sdm3.drawio`：三页可编辑图，分别是总连接、积分器连接、常规 OTA 信号支路；不是 Virtuoso/xschem 可直接导入的原理图。
- `sdm3.png`、`integrator.png`、`ota_core.png`：图纸预览。
- `devices.csv`：展开到器件的完整连接表；MOS 的节点顺序为 D/G/S/B，W/L 单位为 µm。
- `config.json`、`netlist_audit.json`：参数、网表哈希、器件统计。
- `results/`：每次仿真的测试台、不可变 DUT 快照、原始数据、日志和结果。
- `sdm3_fast.spi`：仅共享重复 BSIM 模型卡的仿真版本；未替换晶体管方程，**不用于 Monte Carlo**。

核心内包含：三个全差分 telescopic-cascode OTA 及其 CMFB、三级 SC 积分器、六路自举采样开关、无源电容前馈求和、七个动态比较器和 SR 锁存器、温度计码编码器、七单元反馈 DAC、MOS 实现的 DWA，以及 CMOS 非重叠/延迟时钟逻辑。没有理想积分器、理想比较器或理想受控开关。

供电、VCM、Vrefp/Vrefn、三路参考电流、主时钟和复位是外部接口。参考/偏置发生器、输入驱动器、数字抽取滤波器、版图及寄生提取未包含。32 个电阻目前为 SPICE 线性电阻，尚未映射为工艺电阻版图器件。

## 系统参数和连接

| 参数 | 数值 |
|---|---:|
| VDD / VCM | 1.8 V / 0.9 V |
| fs / OSR / BW | 5.12 MHz / 128 / 20 kHz |
| 量化器 | 3-bit，8 个输出码，7 个比较器 |
| Vrefp / Vrefn | 1.3 V / 0.5 V |
| DAC 差分电平 | `(2*k-7)*0.8/7 V`，k=0…7 |
| 测试输入 | 差分峰值 0.4 V，两个输入各为 0.9±0.2 V |
| 第一级 Cs / Ci | 每侧 20 pF / 40 pF |
| 第二级 Cs / Ci | 每侧 2 pF / 1.042693 pF |
| 第三级 Cs / Ci | 每侧 0.5 pF / 0.996076 pF |
| 第一级反馈 DAC | 每侧 7 个 `20/7 pF` 电容单元 |
| 自举电容，级1/2/3 | 每路 4 / 0.25 / 0.125 pF |
| 外部 OTA 参考电流 | 35 / 3 / 1.5 µA；不是各 OTA 总电流 |

理想的差分状态方程为：

```text
y[n]    = u[n] + 2.660861*x1[n] + 0.773365*x2[n] + 0.335838*x3[n]
v[n]    = Q3(y[n])
x1[n+1] = x1[n] + 0.5*(u[n] - v[n])
x2[n+1] = x2[n] + 1.918110*x1[n]
x3[n+1] = x3[n] + 0.501970*x2[n]
```

三个积分器同时采样旧状态，再同时更新；量化及反馈在本周期积分前完成。无源求和电容总计每侧 2 pF，输出除以 `G=4.770064`，比较器参考阈值同步缩小。实际增益受到比较器输入寄生、有限 OTA 增益、建立误差和开关注入影响，不能把上述理想方程当作晶体管仿真结果。

时序为：φ1 采样 → 释放采样顶板 → φ1-late 释放采样底板 → 求和电容底板回 VCM → 比较/锁存 → φ2 积分。DWA 指针在下一个 φ1 起始用上一周期码更新，在当前 φ2 保持固定；选中单元数保持等于量化器码值。

## 常规 OTA 的器件选择

OTA1 是标准 NMOS 输入 telescopic cascode 单级放大器，含 PMOS 有源负载、上下 cascode、尾电流源、偏置复制支路以及独立 CMFB。输入差分对保持对称；没有多差分对线性化或额外输入对地电容补丁。

| OTA1 器件 | 总 W / L（µm） |
|---|---:|
| XINP / XINN | 979.2 / 6 |
| XNCP / XNCN | 36.4 / 0.7 |
| XPCN / XPCP | 70.72 / 0.35 |
| XPTN / XPTP | 913.92 / 4.9 |
| XTAIL | 163.2 / 0.5 |

增大输入对和负载面积用于降低低频闪烁噪声，代价是更大的寄生电容。这些尺寸仍需结合完整积分器建立和稳定性调整。

TT、27°C 的独立开环测试：

| 项目 | OTA1 | OTA2 | OTA3 |
|---|---:|---:|---:|
| 每输出外加测试负载 | 17 pF | 2 pF | 1 pF |
| DC 差分增益 | 70.86 dB | 53.74 dB | 48.57 dB |
| 单位增益频率 | 12.83 MHz | 7.17 MHz | 6.12 MHz |
| 单位反馈相位裕量 | 47.48° | 85.59° | 83.16° |
| 静态供电功耗，含该 OTA 偏置/CMFB | 0.324 mW | 0.0284 mW | 0.0143 mW |
| 1 Hz–20 kHz 连续时间差分输入噪声 | 1.99 µV RMS | 18.77 µV RMS | 18.83 µV RMS |

详见 `results/ota_characterization.json`。这些负载是独立测试条件，**单位反馈相位裕量不是切换电容积分器的实际环路相位裕量**。OTA1 的余量偏小，不能据此宣称已完成积分器稳定性验收。

五个 OTA1 开环角点：增益约 67.4–72.8 dB、单位增益频率约 10.3–15.1 MHz、输出共模约 0.900 V；详见 `results/ota1_pvt.json`。这不构成整个 SDM 的 PVT 验证。

## 噪声预算的边界

0.4 V 差分峰值正弦对应 0.28284 V RMS，100 dB SNDR 允许的总带内噪声加失真为 **2.828 µV RMS**。

每侧 Cs=20 pF、OSR=128 时，仅按独立采样热噪声的理想估算：

```text
sqrt(2*k*T/(Cs*OSR)) ≈ 1.80 µV RMS  (27°C)
```

这里 OSR 对采样白噪声功率的抑制已经计入。连续时间 OTA 的低频闪烁噪声不能再直接除以 OSR。1.99 µV 的 OTA 连续时间噪声与上述采样估算仅做平方和，就已约 2.68 µV；尚未计入 OTA 噪声折叠、其它开关热噪声、参考噪声、失真和失配。**因此当前噪声预算余量很小，不能认定满足 100 dB。** 后续需要周期采样噪声分析或经验证的等效模型。

ngspice 噪声测试采用单个 AC=1 的差分激励，经测试台中无噪声的 ±0.5 分配到两个输入，避免差分归一化歧义。解释可参照 [ngspice 官方手册](https://ngspice.sourceforge.io/docs/ngspice-manual.pdf) 的 Noise Analysis。

普通 `.tran` 不包含 MOS 内禀随机热噪声和闪烁噪声；即使长记录 FFT 达到 100 dB，也不能单独证明含噪声的 SNDR 达标。此前纯行为模型约 122 dB 的量化噪声结果不能作为此电路的性能。

## 复现

本次当前网表的检查汇总见 `VERIFICATION.json`：

- 7 路比较器：8 个测试电平均得到正确温度计码和二进制码。
- DWA：16 个测试码序列的选中数、轮换顺序、模 7 指针回绕正确。
- 时钟：独立负载测试以及完整电路记录中 φ1/φ2 无重叠。
- 完整闭环：`results/fast_full_tt_32_b4ec9d4d27/`，TT、20 kHz、差分峰值 0.4 V，32 个时钟，丢弃初始 10 个后检查 22 个输出码，全部有效且二进制编码一致。三个差分状态峰值约 0.182 / 0.328 / 0.390 V。
- 完整闭环 VDD 侧平均功耗约 **0.681 mW**；Vrefp/Vrefn 端合计约 **0.041 mW**。未包含外部 VCM、主时钟、输入驱动及参考发生器自身功耗。
- 原始 PDK 层次网表与共享模型卡版本的 OTA1 AC 最大相对差约 `3.94e-10`，工作点最大绝对差约 `3.42e-9`；详见 `results/model_equivalence.json`。

这份完整瞬态仅约 6.25 µs 的复位后记录，甚至不包含一个 20 kHz 信号周期，**只能检查短时工作，不能证明长期稳定或带内 SNDR**。另有旧版 OTA 的 64 时钟 / 80 kHz 历史测试，不能作为当前版本的性能结果。

在本目录用 PowerShell 运行：

```powershell
D:\software\python.exe build_sdm.py
if ($LASTEXITCODE -ne 0) { throw 'netlist generation failed' }
D:\software\python.exe compile_models.py
if ($LASTEXITCODE -ne 0) { throw 'model compilation failed' }
D:\software\python.exe inspect_netlist.py
D:\software\python.exe run_sdm.py clocks --fast
D:\software\python.exe run_sdm.py quantizer --fast
D:\software\python.exe test_dwa.py
D:\software\python.exe characterize_otas.py
D:\software\python.exe check_pvt.py
D:\software\python.exe run_sdm.py full --fast --cycles 32 --fin 20000
```

`run_sdm.py full` 是**功能瞬态检查**，32 个时钟不足以评估 20 kHz 带内 SNDR。提高 `--cycles` 会显著增加运行时间；需要相干采样、丢弃启动段、足够长记录以及数值精度收敛检查才能做 FFT。当前脚本不会从短记录伪造 SNDR。

每个测试目录名包含 DUT+测试台哈希，内部 `dut_snapshot.spi` 是该次实际仿真的电路。完整电路短仿真在这台机器上仍需数分钟。旧版结果不得混作当前网表结果；失败/超时目录不构成功能通过证据。

## 模型、来源与许可

PDK：`E:/Qoder_proj/sky130_pdk/sky130/continuous/sky130.lib.spice`。

OTA / bootstrap 参考源分别为 Analog Design Bench 的 `sky130-telescopic-cascode-ota-pvt-fix` 与 `sky130-bootstrap-sampler-fft`；量化器参照常规动态比较器结构和 `sky130-flash-adc-3bit-pvt` 任务。尺寸、CMFB 器件面积、自举驱动规模和连接已针对本 SDM 修改。来源详见 `provenance.json`。

参考电路属于原仓库的 **CC BY-NC 4.0** 内容。保留原仓库 `LICENSE` 和 `LICENSES/CC-BY-NC-4.0.txt` 中的约束；本设计含这些参考电路的派生内容。PDK 原始许可不变。
