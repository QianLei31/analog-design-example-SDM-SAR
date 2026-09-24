set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
nohup python3 "$root/project/spectre/scripts/run_spectre.py" --profile precision --cycles 16 --warmup 4 --output strobe --threads 4 --relref sigglobal --robust --timeout 300 > "$root/project/spectre/results/launch_precision_robust.log" 2>&1 < /dev/null &
echo $!
sleep 1
nohup python3 "$root/project/spectre/scripts/run_spectre.py" --profile reference --cycles 16 --warmup 4 --output strobe --threads 4 --relref sigglobal --robust --cmin 1e-18 --timeout 600 > "$root/project/spectre/results/launch_reference_robust.log" 2>&1 < /dev/null &
echo $!
