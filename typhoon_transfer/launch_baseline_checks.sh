set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
nohup python3 "$root/project/spectre/scripts/run_spectre.py" --profile baseline --cycles 32 --warmup 8 --output strobe --threads 2 --relref sigglobal --timeout 600 > "$root/project/spectre/results/launch_baseline.log" 2>&1 < /dev/null &
echo $!
sleep 1
nohup python3 "$root/project/spectre/scripts/run_spectre.py" --profile baseline --cycles 32 --warmup 8 --output strobe --threads 2 --relref sigglobal --reset-aligned --timeout 600 > "$root/project/spectre/results/launch_baseline_aligned.log" 2>&1 < /dev/null &
echo $!
