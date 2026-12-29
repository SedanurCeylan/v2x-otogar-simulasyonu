# Kavsak (2026-12-26, v15): yan kollar duz, koseler yuvarlak, yan kollarda 2 aracli cep + isiksiz serbest sag donus seridi, kuzey/guney paralel, refuj 0,8 m.
set -e
source env.sh; N=netconvert
$N --osm-files kuzey.osm --keep-edges.in-geo-boundary 30.5445,37.7793,30.5495,37.783 --keep-edges.by-vclass passenger --geometry.remove --node-files join.xml --tls.guess-signals --tls.guess-signals.dist 50 --tls.join --tls.discard-simple --no-turnarounds -o a.net.xml
$N -s a.net.xml --plain-output-prefix ham --output-file /dev/null
python3 serit.py && python3 duzelt.py
$N -n ham.nod.xml -e ham.edg.xml -x ham.typ.xml --no-turnarounds --tls.left-green.time 0 -o b.net.xml
$N -s b.net.xml --connection-files serbest2.con.xml --tls.rebuild --tls.left-green.time 0 -o otogar.net.xml
# Sinyal plani ozgun A/B iki fazli plan olarak korunur (RsuApp otogar_veri.txt'deki durum dizilerini kullanir)
python3 - <<'P'
import re
s=open('otogar.net.xml').read()
tl='''<tlLogic id="GS_Otogar" type="static" programID="0" offset="0">
        <phase duration="41" state="rrGGGgrrGGg"/>
        <phase duration="3"  state="rryyyyrryyy"/>
        <phase duration="1"  state="rrrrrrrrrrr"/>
        <phase duration="41" state="GgrrrrGgrrr"/>
        <phase duration="3"  state="yyrrrryyrrr"/>
        <phase duration="1"  state="rrrrrrrrrrr"/>
    </tlLogic>'''
open('otogar.net.xml','w').write(re.sub(r'<tlLogic.*?</tlLogic>',tl,s,flags=re.S))
P
rm -f a.net.xml b.net.xml ham.*
python3 hazirla.py
