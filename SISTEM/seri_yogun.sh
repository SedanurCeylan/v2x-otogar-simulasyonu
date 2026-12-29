source env.sh
export ROTA=rotalar_yogun.rou.xml
printf '%s\n' "normal 1" "normal 2" "normal 3" "normal 4" "normal 5" "ddos 1" "ddos 2" "ddos 3" "ddos 4" "ddos 5" "sybil 1" "sybil 2" "sybil 3" "sybil 4" "sybil 5" "replay 1" "replay 2" "replay 3" "replay 4" "replay 5" | xargs -P 6 -L 1 sh -c 'python kos.py $0 $1 x'
echo HEPSI_BITTI
