#!/bin/bash
set -e
cd "$(dirname "$0")/SISTEM"
source env.sh
python analiz.py
open KARSILASTIRMA
