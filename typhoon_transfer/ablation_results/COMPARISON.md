# 理想模块替换对照

| 电路 | SNDR / dB | HD3 / dBc | 相对原电路 ΔSNDR | 状态 |
|---|---:|---:|---:|---|
| 原晶体管电路 | 75.2011 | -77.2595 | 0 | 完成 |
| ideal_ota1 | 93.5172 | -93.6137 | +18.3161 | complete |
| ideal_all_otas | 93.5242 | -93.5571 | +18.3230 | complete |
| ideal_samplers | 75.1444 | -77.0643 | -0.0568 | review_diagnostics |
| ideal_comparator_cores | 76.2610 | -85.9433 | +1.0598 | complete |
| ideal_feedback_switches | 77.4033 | -79.7704 | +2.2021 | review_diagnostics |
| ideal_all_sc_switches | — | — | — | smoke_failed |
| ideal_otas_and_sc | — | — | — | smoke_failed |
| ideal_analog_chain | — | — | — | smoke_failed |

所有组保留原电容值；OTA 理想化也改变建立系数、CMFB 和寄生负载。只作模块归因，不是原晶体管电路性能。需结合日志数值收敛判断。
