set -e
source env.sh
bash seri_yogun.sh > seri_yogun.log 2>&1     # 4 senaryo x 5 tohum, talep x2,3 (rotalar_yogun.rou.xml)
python analiz.py > analiz.log 2>&1
python ozet_grafik.py
