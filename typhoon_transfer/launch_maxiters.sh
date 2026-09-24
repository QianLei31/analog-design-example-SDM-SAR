set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
nohup python3 "$root/project/spectre/scripts/run_spectre.py" --profile debug --cycles 16 --warmup 4 --output strobe --threads 8 --maxiters 100 --timeout 600 > "$root/project/spectre/results/launch_debug16_maxiters.log" 2>&1 < /dev/null &
echo $! > "$root/project/spectre/results/launch_debug16_maxiters.pid"
nohup python3 "$root/project/spectre/scripts/run_spectre.py" --profile precision --cycles 16 --warmup 4 --output strobe --threads 8 --maxiters 100 --timeout 600 > "$root/project/spectre/results/launch_precision16_maxiters.log" 2>&1 < /dev/null &
echo $! > "$root/project/spectre/results/launch_precision16_maxiters.pid"
printf 'Started bounded debug and conservative-precision checks.\n'
