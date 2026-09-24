# 修正版入口

`ota_stage1.spi`为本次低功耗首级OTA：双差分输入级、长沟道尾电流镜、每侧56 pF PDK MIM旁路。

- IREF=10 µA；VDD=1.8 V；VCM=0.9 V。
- 外接Cs=20 pF、Ci=40 pF、额外Cp=4 pF、CL=2 pF，均为每侧值。
- 使用`configuration.json`里的CIFF矩阵，不要直接接回旧a1=1.185的矩阵。
- TT功耗约0.319 mW；UGB在17 pF/侧测试负载下约9.38 MHz，在31.3 pF/侧下约4.99 MHz。
- 真实首级＋理想其余模块的确定性闭环验证：TT 109.44 dB、SS 110.55 dB、FF 115.07 dB。**没有完成随机噪声100 dB签核。**

完整说明：项目根目录`07_repaired_lowpower_circuit.md`。原始证据路径与哈希见`verification.json`。
