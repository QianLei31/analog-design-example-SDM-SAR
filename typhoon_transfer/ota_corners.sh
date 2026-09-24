set -e
root=/project/BMI_SMIC180BCDM/qianl21/SKY130_SDM_100dB_20kHz
source "$root/project/spectre/env.sh"
for corner in tt ss ff sf fs; do
 python3 "$root/project/spectre/scripts/run_spectre.py" --case ota --profile reference --corner "$corner" --threads 2 --timeout 60
done
