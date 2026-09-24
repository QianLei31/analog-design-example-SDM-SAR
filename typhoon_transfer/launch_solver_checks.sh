set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
nohup python3 "$root/project/spectre/scripts/run_spectre.py" --profile reference --cycles 16 --warmup 4 --output strobe --threads 8 --relref sigglobal --timeout 600 > "$root/project/spectre/results/launch_reference_sigglobal.log" 2>&1 < /dev/null &
echo $! > "$root/project/spectre/results/launch_reference_sigglobal.pid"
nohup python3 "$root/project/spectre/scripts/run_spectre.py" --profile precision --cycles 16 --warmup 4 --output strobe --classic --method trapgear2 --relref sigglobal --timeout 600 > "$root/project/spectre/results/launch_classic_precision.log" 2>&1 < /dev/null &
echo $! > "$root/project/spectre/results/launch_classic_precision.pid"
printf 'Started bounded accuracy/reference-engine checks without circuit changes.\n'
