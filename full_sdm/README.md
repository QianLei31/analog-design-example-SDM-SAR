# SKY130 常规 OTA 三阶、3-bit SDM

当前版本已修正无源求和/量化器接口、每拍判决时序、积分反馈电容配比及后两级自举关断钳位，并完成 320 周期全晶体管功能回归。**100 dB SNDR 仍是未完成验证的目标。**

[修改与回归报告](REVISION_REPORT.md) · [修改前诊断](revisions/before_interface_fix/SIMULATION_REPORT.md) · [验证清单](VERIFICATION.json)

## 当前电路

`sdm3.spi` 为权威层次网表，包含三个全差分 telescopic-cascode OTA 及 CMFB、三级 SC 积分器、六路自举采样开关、无源 SC 前馈求和、7 个动态比较器与锁存/编码、7 单元反馈 DAC、DWA 以及 CMOS 相位逻辑。

有源模块均由 SKY130 MOS 实现；电容为 PDK MIM 模型。32 个原有电阻及新增相位延迟电阻仍为线性 SPICE 电阻。供电、VCM、参考电压、电流、输入、主时钟和复位为外部端口。参考发生器、数字抽取滤波器、版图/寄生提取没有包含。

- `sdm3.spi`：当前可仿真电路。
- `sdm3_fast.spi`：共享重复 BSIM 模型卡的等效仿真版本，只用于确定性工艺角，不能用于失配 Monte Carlo。
- `config.json`：当前参数及网表哈希。
- `sdm3.drawio`：总连接、积分器连接与 OTA 信号支路三页图；不是 Virtuoso 可直接导入的原理图。
- `devices.csv`：展开器件的 D/G/S/B 连接表及 W/L。
- `ACTIVE_REVISION.json`：当前版本对应的完整仿真数据位置。

## 参数

VDD=1.8 V，VCM=0.9 V，Vrefp/Vrefn=1.3/0.5 V；fs=5.12 MHz，OSR=128，目标信号带宽20 kHz，测试差分峰值0.4 V。反馈 DAC 的八个差分电平为 `(2*k-7)*0.8/7 V`。

| 积分器 | 每侧 Cs / pF | 每侧 Ci / pF | 物理 Cs/Ci | 采样增量目标 |
|---|---:|---:|---:|---:|
| 1 | 20 | 36.578 | 0.546777 | 0.5 |
| 2 | 2 | 0.939884 | 2.12792 | 1.91811 |
| 3 | 0.5 | 0.952647 | 0.524853 | 0.50197 |

物理电容比例略高于采样增量目标，用于补偿 TT 下有限建立造成的增量损失。实际结果见回归报告；这不能替代全电路工艺角检查。

三个 OTA 保持原晶体管尺寸和35/3/1.5 µA参考电流。OTA1仍是对称 NMOS 输入的普通 telescopic cascode，W/L=979.2/6 µm输入对，独立 CMFB。独立17 pF负载下原有约12.8 MHz单位增益频率与0.324 mW静态功耗的条件没有改变；完整 SC 闭环负载与该独立测试不同。

前馈权重为 `1, 2.660861, 0.773365, 0.335838`，每侧总求和电容2 pF。比较器输入/参考对W/L=1/0.18 µm，尾管W/L=0.5/1.333333 µm，每输出附加电容12.5 fF。第二相经60 kΩ/100 fF及CMOS缓冲后移，判决时间增加；实际相位和脉宽以仿真为准。

## 复现

在本目录执行：

```powershell
D:\software\python.exe build_sdm.py
if ($LASTEXITCODE -ne 0) { throw 'build failed' }
D:\software\python.exe compile_models.py
if ($LASTEXITCODE -ne 0) { throw 'model compilation failed' }
D:\software\python.exe inspect_netlist.py
D:\software\python.exe check_loaded_quantizer.py --toggle --threads 2
D:\software\python.exe run_extended.py --cycles 320 --fin 20000 --threads 4 --chunk 32
```

ngspice位于 `../ota/tools/Spice64/bin/ngspice_con.exe`，PDK位于 `E:/Qoder_proj/sky130_pdk/sky130/continuous/sky130.lib.spice`。设置环境变量 `SDM_DESIGN_DIR` 可测试独立候选目录。每个仿真目录保留不可变DUT快照、测试台、日志及原始数据；不要将不同哈希版本混用。

`run_extended.py` 的 stop/resume 保留电路状态，断点用于保存进度。320周期回归仍需数十分钟。其256点保留段的频率分辨率20 kHz，无法给出带内SNDR。

## 未完成的验收

普通 `.tran` 不含器件内禀随机热噪声和闪烁噪声。本次未完成长记录SNDR、采样噪声、失配、整个SDM的PVT、版图寄生及可靠性验证。原有第一级噪声预算余量仍较小；不能把本次功能修正当作100 dB已达标。

## 来源

OTA和自举电路以本地 Analog Design Bench 参考电路为基础，来源见 `provenance.json`。相关参考内容及派生内容遵循原仓库 **CC BY-NC 4.0**，文本见 `REFERENCE_LICENSE.txt`、`CC-BY-NC-4.0.txt`；PDK原许可不变。
