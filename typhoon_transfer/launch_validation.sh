set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
python3 "$root/project/spectre/scripts/convert_models.py" --root "$root" > "$root/project/spectre/results_conversion.log"
python3 "$root/project/spectre/scripts/run_spectre.py" --case ota --profile reference --threads 4
nohup python3 "$root/project/spectre/scripts/run_spectre.py" --case full --profile debug --cycles 32 --warmup 10 --output all --threads 8 > "$root/project/spectre/results/launch_full_debug32.log" 2>&1 < /dev/null &
echo $! > "$root/project/spectre/results/launch_full_debug32.pid"
printf 'Full transient worker PID: '
cat "$root/project/spectre/results/launch_full_debug32.pid"
