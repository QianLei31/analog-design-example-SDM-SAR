set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
nohup python3 "$root/project/spectre/scripts/run_spectre.py" --profile tran_precise --method traponly --cycles 16 --warmup 4 --output strobe --threads 2 --relref sigglobal --maxiters 20 --timeout 300 > "$root/project/spectre/results/launch_tran_trap.log" 2>&1 < /dev/null &
echo $!
