set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
python3 -m py_compile "$root/project/spectre/scripts/run_sndr.py" "$root/project/spectre/scripts/correct_sndr_postprocess.py"
python3 "$root/project/spectre/scripts/correct_sndr_postprocess.py" --job "$root/project/spectre/results/sndr_8k_20260922T102227Z"
job="$root/project/spectre/results/sndr_noise_8k_20260922T164704Z"
nohup python3 "$root/project/spectre/scripts/correct_sndr_postprocess.py" --job "$job" --wait > "$job/fft_correction.log" 2>&1 < /dev/null &
printf '%s\n' "$!" > "$job/fft_correction.pid"
printf 'Noise postprocessing correction armed; physical simulation remains unchanged. PID=%s\n' "$!"
