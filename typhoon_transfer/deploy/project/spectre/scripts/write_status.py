#!/usr/bin/env python3
"""Render a compact handoff from measured results, without performance extrapolation."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[3]
report=json.loads((ROOT/'project/spectre/results/validation_summary.json').read_text())
ota=[r for r in report['runs'] if r['case']=='ota' and r.get('returncode')==0 and 'metrics' in r]
full=[r for r in report['runs'] if r['case']=='full']
good=[r for r in full if r.get('returncode')==0]
clean=[r for r in good if r['status']=='complete']
lines=['# Typhoon 迁移与实测状态','',
 '已完成 PDK / 当前 SDM 工程迁移、原始文件校验、Spectre 配置和短瞬态运行。完整 SDM 的高精度误差收敛及 100 dB SNDR 尚未签核。','',
 '- 服务器根目录：`'+str(ROOT)+'`。',
 '- 使用独立 SSH / batch Spectre 21.1.0.612.isr15 + APS；不是 Virtuoso ADE 工程。',
 '- 原始 PDK / 网表保持不变；额外的模型语法适配、重建脚本、五角模型和测试台都在 `project/spectre/`。',
 '- 原始迁移 960 个文件，SHA256 全部匹配。',
 '- 下述耗时为真实 wall time；不同运行有并发负载，不能直接作为单线程/多线程加速比较。','',
 '## 已跑通的完整晶体管级瞬态','',
 '| 配置 | cmin | 时长 | 耗时 | 正确采样数 | 日志状态 |','|---|---:|---:|---:|---:|---|']
for r in good:
 a=r['arguments'];s=r.get('corrected_samples',{});state='零错误、零警告' if r['status']=='complete' else '完成，但须审查精度警告'
 lines.append('| %s / %s | %.3g F | %.6g us | %.2f s | %s | %s |'%(a['profile'],a.get('method') or 'gear2only',a.get('cmin',0),(1e-6+a['cycles']/5.12e6)*1e6,r['elapsed_s'],s.get('count',''),state))
lines+=['','全部已完成运行均为短 deterministic tran；“采样数”排除了 PSF 额外起终点，并丢弃指定启动周期。各次输出码电平、温度计码单调性、编码一致性见 JSON。','',
 '收紧容限的配置出现 SPECTRE-16780 / minstep 或超时，因此不把“程序运行完成”视作精度验证通过。没有运行长 FFT 或 transient noise。','',
 '## OTA 五角 DC / AC','',
 '| Corner | A0 / dB | UGB / MHz | PM / deg | CM / V | 功耗 / mW |',
 '|---|---:|---:|---:|---:|---:|']
bycorner={r['arguments']['corner']:r for r in ota}
for c in ['tt','ss','ff','sf','fs']:
 if c not in bycorner:continue
 m=bycorner[c]['metrics'];lines.append('| %s | %.6f | %.6f | %.4f | %.9f | %.6f |'%(c,m['A0_dB'],m['UGB_MHz'],m['PM_deg'],m['CM_V'],m['power_mW']))
lines+=['','## 运行入口','',
 '```bash','cd '+str(ROOT),'bash project/spectre/run.sh ota','bash project/spectre/run.sh smoke','bash project/spectre/run.sh audit','```','',
 '`smoke` 使用已完成的 ngspice_match 配置，cmin=0。有效 reltol=1e-4，vabstol=1e-7 V，iabstol=1e-12 A，maxstep=1 ns；并在每个 ADC 采样点强制 strobe。','',
 '完整精度选项和目录说明见 README.md，逐次机器记录见 `project/spectre/results/validation_summary.json`。成功运行的测试台、模型快照和短波形已归档到持久 `results/evidence/`。','',
 '## 短仿真对照','']
for c in report['comparisons']:
 lines+=['- `%s` 与 `%s`：%d 个采样码，相同占比 %.1f%%；三个状态的最大绝对差为 %s V。该差值不是长记录 SNDR 或严格误差界。'%(c['a'],c['b'],c['samples'],100*c['codes_equal_fraction'],', '.join('%.6g'%x for x in c['max_abs_state_difference_V']))]
if not report['comparisons']:lines+=['尚无同一时间网格的有效运行对照。']
lines+=['','## 全部完整电路运行记录','',
 '| Run | 配置 | cmin / F | 状态 | 耗时 / s |','|---|---|---:|---|---:|']
for r in full:
 a=r['arguments'];lines.append('| `%s` | %s | %.3g | %s | %s |'%(r['tag'],a['profile'],a.get('cmin',0),r['status'],('%.2f'%r['elapsed_s']) if r['elapsed_s'] is not None else '运行中'))
lines+=['','生成于 '+report['generated_utc']+'。','']
(ROOT/'STATUS.md').write_text('\n'.join(lines),encoding='utf-8')
print('Wrote STATUS.md; successful full runs:',len(good),'clean:',len(clean))
