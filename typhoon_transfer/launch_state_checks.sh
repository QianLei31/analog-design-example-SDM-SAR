set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
nohup python3 "$root/project/spectre/scripts/run_spectre.py" --profile state_precision --cycles 16 --warmup 4 --output strobe --classic --relref sigglobal --timeout 300 > "$root/project/spectre/results/launch_state_precision.log" 2>&1 < /dev/null &
echo $!
sleep 1
nohup python3 "$root/project/spectre/scripts/run_spectre.py" --profile state_reference --cycles 16 --warmup 4 --output strobe --classic --relref sigglobal --timeout 300 > "$root/project/spectre/results/launch_state_reference.log" 2>&1 < /dev/null &
echo $!
