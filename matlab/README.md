# MATLAB SDM model

Run in MATLAB:

```matlab
cd('E:/analog_Design/sdm_100dB_20kHz/matlab')
results = run_sdm_model;
```

Dependencies: MATLAB, Control System Toolbox, Richard Schreier Delta-Sigma Toolbox. This machine has the latter at `D:/matlab/toolbox/delsig/delsig`. No toolbox source is modified or copied into this project.

The model synthesizes several third-order NTFs with zeros at DC, realizes CIFF, verifies STF=1, screens at 0.4 and 0.56 V differential input peak, and picks the first candidate meeting the 113 dB ideal SQNR target with no quantizer overload in those tests. Diagonal state scaling is based on multiple input amplitudes, frequencies and DC points. The candidate is not an optimized minimum-power design.

## Explicit first-stage finite gain and bandwidth

After the baseline run:

```matlab
r = run_first_stage_sweep;
```

This uses the new default `ni.firstStageModel='sc_onepole'`: finite `ni.A0dB`,
`ni.GBW_Hz`, `ni.CpOverCi`, `ni.integrationTime`, and optional `ni.holdTime`
or `ni.GBWHold_Hz`. `sdm_sc1_coeffs.m` derives a two-state recurrence for output
and virtual-node voltage from charge conservation and an exact one-pole
phase response. The extra virtual-node memory matters when settling is slow.
`GBW_Hz` means A0 times the open-loop dominant-pole frequency, not the closed-loop bandwidth.

The baseline runner explicitly selects `legacy_proxy` to reproduce its earlier
approximate A0 and constant-residual scans. Those historical CSVs are not the
new model's results. Explicit gain/bandwidth scans, plots and MAT files go to
`results/first_stage/`. `test_sc1_nonideal` verifies ideal, DC, zero-bandwidth,
charge-conservation and independent two-phase ODE limits, in addition to the
original simulation/FFT checks.

Do not combine `settlingResidual` or a finite slew-rate setting with
`sc_onepole`: the former double-counts bandwidth, and the latter requires a
nonlinear phase solver. The new model is explicitly linear, with ideal switches
and sampled charge, and does not imply a final transistor gain/GBW requirement.

`sdm_simulate.m` documents the exact sample updates and provides first-integrator leakage/coefficient-error proxies, linear settling error, differential slew and state clipping, full-band sampled kT/C noise, assumed OTA white input noise, and a seven-element unary feedback DAC with optional DWA. Only the requested sweeps in `run_sdm_model.m` are run: not every supported nonideality is characterized.

Important conventions:

- All analog voltages in reports are differential. DAC outer levels are +/-0.8 V; toolbox codes are +/-1, +/-3, +/-5, +/-7. The analog step is 1.6/7 V. This explicit endpoint convention avoids ambiguous “3-bit full scale.”
- States update simultaneously from the previous state. Same-cycle feedback is assumed; a delayed quantizer/DWA path requires re-realization, not silently inserting a register.
- The FFT uses a periodic Hann window with exact coherent input, integrated fundamental power from its three-bin main lobe, and every other positive in-band bin as noise/distortion. Only DC is otherwise excluded. Noise powers include the window normalization.
- kT/C is injected with variance 2kT/C BEFORE filtering. Do not divide it by OSR a second time when generating samples.
- Finite-gain and OTA-noise models are explicitly phenomenological, not extracted SKY130 models. A passing result does not sign off a real OTA, flicker noise, reference circuit or SC implementation.

`test_sdm_model.m` checks FFT amplitude, inclusion of a known harmonic, the expected 1/OSR white-noise power, agreement with the installed `simulateDSM`, and NTF/STF state equations. Results include MAT, CSV, Markdown, editable MATLAB FIG, PNG and vector PDF files under `results/`.

API references: [MATLAB fft](https://www.mathworks.com/help/matlab/ref/fft.html), [exportgraphics](https://www.mathworks.com/help/matlab/ref/exportgraphics.html). Delta-Sigma Toolbox semantics were checked against the installed function headers and source.
