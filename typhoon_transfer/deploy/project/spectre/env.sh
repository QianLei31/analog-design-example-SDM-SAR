#!/usr/bin/env bash
# Source this file in a fresh SSH shell. No system/home startup file is changed.
export SKY130_SDM_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
export SPECTRE_HOME=/eda/cadence/SPECTRE211
export SPECTRE_BIN="$SPECTRE_HOME/tools/bin/spectre"
export PATH="$SPECTRE_HOME/tools/bin:$PATH"
export CDS_AUTO_64BIT=ALL
export LM_LICENSE_FILE="${LM_LICENSE_FILE:-27000@QINQIONG}"
export SDM_RUN_ROOT=/tmp/simcds/qianl21/SKY130_SDM_100dB_20kHz
