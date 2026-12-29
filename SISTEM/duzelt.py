"""Krokiye uyum: 160. Cadde (dogu) cebi 2 serit, serbest sag donus cepten once ayri yoldan kuzey cikisina katilir."""
import xml.etree.ElementTree as E
r = E.parse('ham.edg.xml'); n = E.parse('ham.nod.xml')
R, N = r.getroot(), n.getroot()
cep = r.find("edge[@id='1525542980#0']"); cep.set('numLanes', '2')
# kuzey cikisini birlesme noktasinda bol
k = r.find("edge[@id='1525542981#1']")
E.SubElement(N, 'node', id='D_birles', x='324.20', y='381.0', type='priority')
k.set('to', 'D_birles'); k.set('shape', '326.28,362.00 324.86,373.67 324.20,381.0')
e = E.SubElement(R, 'edge', {'id': '1525542981#1b', 'from': 'D_birles', 'to': '13599415921', 'priority': k.get('priority'), 'numLanes': '2', 'speed': '11.11',
                            'shape': '324.20,381.0 311.89,480.64', 'spreadType': 'center'})
# serbest sag donus yolu
E.SubElement(R, 'edge', {'id': 'D_sag', 'from': '1298338938', 'to': 'D_birles', 'priority': '2', 'numLanes': '1', 'speed': '8.33', 'width': '3',
                         'shape': '362.24,361.91 352.0,366.2 342.5,369.4 334.5,372.6 329.6,376.0 327.2,380.0 326.0,383.5', 'spreadType': 'center'})
r.write('ham.edg.xml'); n.write('ham.nod.xml')

# 2026-12-24: yan kollardaki bosluklari kapat (krokide giris, cikis ve serbest sag donus birbirine bitisik)
r = E.parse('ham.edg.xml'); n = E.parse('ham.nod.xml')
sekil = {
    # 160. Cadde (dogu): cikis cebin hemen altinda, serbest sag donus cebin hemen ustunde
    '114667572#0': '327.6,357.5 336.0,358.3 341.0,358.6 346.0,359.0 354.0,359.6 362.96,360.48',
    'D_sag': '362.24,361.91 354.0,364.6 346.0,366.6 338.0,367.6 333.4,368.4 330.6,369.8 329.0,372.4 328.2,376.2 327.6,381.0',
    # 108. Cadde (bati): cikis cebin hemen ustunde, serbest sag donus cebin hemen altinda
    '114689654#1': '312.9,346.8 305.0,344.5 298.2,342.4 289.5,339.6 281.06,332.87',
    '1491412913': '287.59,334.73 294.0,333.7 301.0,333.7 306.6,332.7 310.0,329.4 312.2,324.4 314.4,319.4 317.25,316.83',
}
for k, v in sekil.items(): r.find(f"edge[@id='{k}']").set('shape', v)
n.find("node[@id='D_birles']").set('x', '326.2')
r.find("edge[@id='1525542981#1']").set('shape', '326.28,362.00 324.86,373.67 326.2,381.0')
r.find("edge[@id='1525542981#1b']").set('shape', '326.2,381.0 311.89,480.64')
for j in ['1298338938','13668394737','1298518675']: n.find(f"node[@id='{j}']").set('radius','1')
r.write('ham.edg.xml'); n.write('ham.nod.xml')

# Kucuk kavsak alaninda cep yine tek arac boyu kalsin: cep baslangici kavsaga 2,5 m yaklastirildi
r = E.parse('ham.edg.xml'); n = E.parse('ham.nod.xml')
n.find("node[@id='D_tek']").set('x','339.0'); n.find("node[@id='D_tek']").set('y','362.8')
n.find("node[@id='B_tek']").set('x','301.8'); n.find("node[@id='B_tek']").set('y','338.8')
r.find("edge[@id='1525542980#0']").set('shape','339.0,362.8 336.02,362.99 326.28,362.00')
r.find("edge[@id='443238636#1']").set('shape','301.8,338.8 305.27,339.78 314.23,342.34')
r.write('ham.edg.xml'); n.write('ham.nod.xml')

# Tek seritten 2 seritli cebe yumusak genisleme: dugum alani 5 m'lik yamuk (kose yerine)
import math
n = E.parse('ham.nod.xml')
for k, (ux, uy) in {'D_tek': (372.0, 364.0), 'B_tek': (287.59, 334.73)}.items():
    d = n.find(f"node[@id='{k}']"); x, y = float(d.get('x')), float(d.get('y'))
    L = math.hypot(x - ux, y - uy); dx, dy = (x - ux) / L, (y - uy) / L; nx, ny = -dy, dx
    px, py = x - 5 * dx, y - 5 * dy
    pts = [(px + nx * 1.5, py + ny * 1.5), (x + nx * 3, y + ny * 3), (x - nx * 3, y - ny * 3), (px - nx * 1.5, py - ny * 1.5)]
    d.set('shape', ' '.join(f'{a:.2f},{b:.2f}' for a, b in pts)); d.attrib.pop('radius', None)
n.write('ham.nod.xml')

# Kavsak ortasi daha kucuk: Otogar dugumunun kose yaricapi kucultuldu
n = E.parse('ham.nod.xml'); n.find("node[@id='Otogar']").set('radius', '1'); n.write('ham.nod.xml')

# v6 (2026-12-24): kirik/dalgali cizgiler yerine duz kenar ve tek parca yumusak yay
import math
r = E.parse('ham.edg.xml'); n = E.parse('ham.nod.xml')
# 160. Cadde: sag donus ayrilma noktasi 10 m doguya; tek siradaki kuyruk bosluksuz dizilsin
n.find("node[@id='1298338938']").set('x', '372.00'); n.find("node[@id='1298338938']").set('y', '364.00'); n.write('ham.nod.xml')
def bez(a, b, ca, cb, k=12, g=0.55):
    L = math.dist(a, b) * g
    p1 = (a[0]+ca[0]*L, a[1]+ca[1]*L); p2 = (b[0]-cb[0]*L, b[1]-cb[1]*L)
    return [((1-t)**3*a[0]+3*(1-t)**2*t*p1[0]+3*(1-t)*t*t*p2[0]+t**3*b[0], (1-t)**3*a[1]+3*(1-t)**2*t*p1[1]+3*(1-t)*t*t*p2[1]+t**3*b[1]) for t in [j/k for j in range(k+1)]]
def yon(a, b): L = math.dist(a, b); return ((b[0]-a[0])/L, (b[1]-a[1])/L)
f = lambda p: ' '.join(f'{x:.2f},{y:.2f}' for x, y in p)
# 160. Cadde cikisi: kavsaktan 1298338938'e duz
# 160. Cadde serbest sag donus: tek siraya bitisik duz kisim, cebin yaninda tek yay, kuzey cikisina paralel katilim
n = E.parse('ham.nod.xml'); n.find("node[@id='D_birles']").set('x', '322.60'); n.find("node[@id='D_birles']").set('y', '392.00'); n.write('ham.nod.xml')
r.find("edge[@id='1525542981#1']").set('shape', '326.28,362.00 324.86,373.67 322.60,392.00')
r.find("edge[@id='1525542981#1b']").set('shape', '322.60,392.00 311.89,480.64')
yol = [(372.0, 364.0)] + bez((366.0, 365.4), (347.0, 366.4), (-1, 0.05), (-1, 0.02), 4) + bez((343.0, 367.2), (329.8, 378.0), (-1, 0), (-0.12, 0.99), 10) + bez((329.4, 381.0), (324.6, 392.4), (-0.1, 1), (-0.25, 0.97), 5)
r.find("edge[@id='D_sag']").set('shape', f(yol))
# 160. Cadde cikisi tek siranin hemen altinda
r.find("edge[@id='114667572#0']").set('shape', f([(327.6, 359.6), (339.0, 360.3), (372.0, 362.5)]))
# 108. Cadde cikisi: kavsaktan 1298518675'e duz
r.find("edge[@id='114689654#1']").set('shape', f([(312.9, 346.8), (281.06, 332.87)]))
# 108. Cadde serbest sag donus: cebe paralel duz kisim + tek yay
u = yon((287.59, 334.73), (301.8, 338.8))
a, b = (287.59, 334.73), (304.0, 334.9)
r.find("edge[@id='1491412913']").set('shape', f(bez(a, b, u, u, 6)[:-1] + bez(b, (317.25, 316.83), u, (0.1, -1), 12, 0.45)))
r.write('ham.edg.xml')

# v7 (2026-12-24): 160. Cadde 108. Cadde ile ayni hizada (kavsak ortasi daralir); sag donus koseye yapisik kisa yay
r = E.parse('ham.edg.xml'); n = E.parse('ham.nod.xml')
Qe, P0e = (372.0, 364.0), (334.5, 352.0)
L = math.dist(Qe, P0e); ux, uy = (Qe[0]-P0e[0])/L, (Qe[1]-P0e[1])/L
C = lambda s, o=0: (P0e[0]+ux*s-uy*o, P0e[1]+uy*s+ux*o)   # o>0: kuzey (giris tarafi)
r.find("edge[@id='1525542980#0']").set('shape', f([C(7), C(0)]))
d = n.find("node[@id='D_tek']"); x, y = C(9); d.set('x', f'{x:.2f}'); d.set('y', f'{y:.2f}')
d.set('shape', f([C(7), C(7, 6.4), C(11, 3.2), C(11)]))
r.find("edge[@id='D_tek']").set('shape', f([Qe, C(11)]))
r.find("edge[@id='114667572#0']").set('shape', f([C(0), Qe]))
# kuzey cikisi: kavsaktan kisa bir parca, sag donus hemen katilir
Db = (326.3, 372.0)
n.find("node[@id='D_birles']").set('x', f'{Db[0]:.2f}'); n.find("node[@id='D_birles']").set('y', f'{Db[1]:.2f}')
r.find("edge[@id='1525542981#1']").set('shape', f([(326.6, 359.5), Db]))
r.find("edge[@id='1525542981#1b']").set('shape', f([Db, (311.89, 480.64)]))
for e in ['1525542980#0', 'D_tek', '114667572#0']:
    for a in ['width', 'spreadType']: r.find(f"edge[@id='{e}']").attrib.pop(a, None)
# sag donus (3 m genis, merkezden): tek siranin hemen yaninda (o 3.2-6.2), cep boyunca cebin hemen disinda (o 6.4-9.4),
# koseden kisa yayla (ikinci derece Bezier, teget dogrularin kesisimi kontrol noktasi) kuzey cikisinin sag seridine
def q(a, k, b, m=10): return [((1-t)**2*a[0]+2*(1-t)*t*k[0]+t*t*b[0], (1-t)**2*a[1]+2*(1-t)*t*k[1]+t*t*b[1]) for t in [j/m for j in range(m+1)]]
S = C(8, 7.9); xT = 331.3; t = (S[0]-xT)/ux; K = (xT, S[1]-uy*t); T = (xT, 365.5)
sm = lambda z: z*z*(3-2*z)
yol = [C(L, 4.7)] + [C(12-4*z, 4.7+3.2*sm(z)) for z in [j/6 for j in range(7)]] + q(S, K, T) + [(329.2, 372.5)]
r.find("edge[@id='D_sag']").set('shape', f(yol))
r.write('ham.edg.xml'); n.write('ham.nod.xml')

# Kavsak alani: kollarin durma cizgisi uclarini duz kenarlarla birlestiren cokgen (koselerde bosluk/cikinti yok)
import os
if os.path.exists('otogar_sekil.txt'):
    n = E.parse('ham.nod.xml'); n.find("node[@id='Otogar']").set('shape', open('otogar_sekil.txt').read().strip()); n.write('ham.nod.xml')

# v9 (2026-12-24): 160. Cadde serbest sag donus ayri yol degil; cebin kuzeyinde ucuncu serit, kavsaktan isiksiz kuzey cikisina.
# Arkada: tek sira (serit 1) + yaninda sag donus seridi (serit 0). Ada/kaldirim yok.
r = E.parse('ham.edg.xml'); n = E.parse('ham.nod.xml')
R = r.getroot(); R.remove(r.find("edge[@id='D_sag']"))
r.find("edge[@id='1525542980#0']").set('numLanes', '3')
r.find("edge[@id='D_tek']").set('numLanes', '2')
n.find("node[@id='D_tek']").set('shape', f([C(7), C(7, 9.6), C(11, 6.4), C(11)]))
r.write('ham.edg.xml'); n.write('ham.nod.xml')

# v10 (2026-12-24): 108. Cadde yolun kendi dogrultusunda (OSM 2245840726 -> 1298518675) kavsaga gelir; kuzeyden saga donus
# dogrudan koseden yapilir. Serbest sag donus ayri yol degil, cebin guneyinde ucuncu serit (isiksiz guney cikisina).
r = E.parse('ham.edg.xml'); n = E.parse('ham.nod.xml')
Qw = (281.06, 332.87); A = (115.90, 238.10)
L = math.dist(Qw, A); ux, uy = (Qw[0]-A[0])/L, (Qw[1]-A[1])/L          # dogu-kuzeydogu
P0w = (Qw[0]+ux*28.5, Qw[1]+uy*28.5)
Cw = lambda s, o=0: (P0w[0]-ux*s+uy*o, P0w[1]-uy*s-ux*o)              # s: kavsaktan geriye, o>0: guney (giris tarafi)
for e in ['443238636#1', 'B_tek', '443238636#0', '114689654#1']:
    for a in ['width', 'spreadType']: r.find(f"edge[@id='{e}']").attrib.pop(a, None)
R = r.getroot(); R.remove(r.find("edge[@id='1491412913']"))
r.find("edge[@id='443238636#1']").set('numLanes', '3')
r.find("edge[@id='B_tek']").set('numLanes', '2')
r.find("edge[@id='443238636#1']").set('shape', f([Cw(7), Cw(0)]))
r.find("edge[@id='114689654#1']").set('shape', f([Cw(0), Qw]))
d = n.find("node[@id='B_tek']"); x, y = Cw(9); d.set('x', f'{x:.2f}'); d.set('y', f'{y:.2f}')
d.set('shape', f([Cw(7), Cw(7, 9.6), Cw(11, 6.4), Cw(11)]))
s13 = 21.0; x, y = Cw(s13); n.find("node[@id='13668394737']").set('x', f'{x:.2f}'); n.find("node[@id='13668394737']").set('y', f'{y:.2f}')
r.find("edge[@id='B_tek']").set('shape', f([Cw(s13), Cw(11)]))
r.find("edge[@id='443238636#0']").set('shape', f([Qw, Cw(s13)]))
r.write('ham.edg.xml'); n.write('ham.nod.xml')

# Tek seritten iki serite (sira + sag donus) gecis de koseli olmasin: 4 m'lik yamuk dugum alani
r = E.parse('ham.edg.xml'); n = E.parse('ham.nod.xml')
s0 = s13 + 4
r.find("edge[@id='443238636#0']").set('shape', f([Qw, Cw(s0)])); r.find("edge[@id='B_tek']").set('shape', f([Cw(s13), Cw(11)]))
n.find("node[@id='13668394737']").set('shape', f([Cw(s0), Cw(s0, 3.2), Cw(s13, 6.4), Cw(s13)]))
Le = math.dist(Qe, P0e); ex, ey = (Qe[0]-P0e[0])/Le, (Qe[1]-P0e[1])/Le
Ce = lambda s, o=0: (P0e[0]+ex*s-ey*o, P0e[1]+ey*s+ex*o)
r.find("edge[@id='D_tek']").set('shape', f([Ce(Le-4), Ce(11)])); r.find("edge[@id='114667572#0']").set('shape', f([Ce(0), Ce(Le-4)]))
n.find("node[@id='1298338938']").set('shape', f([Ce(Le-4, -3.2), Ce(Le, -3.2), Ce(Le, 3.2), Ce(Le-4, 6.4)]))
r.write('ham.edg.xml'); n.write('ham.nod.xml')

# v11 (2026-12-24): krokideki gibi elle kurulan kavsak. Cerceve: kuzey-guney yolu ekseni (v) ve ona dik (h), merkez Otogar.
# Yan kollar h dogrultusunda duz; kollarin durma cizgileri kuzey/guney yolunun kenarina dayali; dort kosede yuvarlak kaldirim donusu.
r = E.parse('ham.edg.xml'); n = E.parse('ham.nod.xml')
O = (320.28, 352.05); vv = (-0.13, 0.99); _l = math.hypot(*vv); vv = (vv[0]/_l, vv[1]/_l); hh = (vv[1], -vv[0])
Wp = lambda a, b: (O[0]+a*hh[0]+b*vv[0], O[1]+a*hh[1]+b*vv[1])
def nod(i, a, b): x, y = Wp(a, b); d = n.find(f"node[@id='{i}']"); d.set('x', f'{x:.2f}'); d.set('y', f'{y:.2f}'); d.attrib.pop('shape', None); d.attrib.pop('radius', None); return d
def sek(i, pts): r.find(f"edge[@id='{i}']").set('shape', f([Wp(*p) for p in pts]))
def nsek(d, pts): d.set('shape', f([Wp(*p) for p in pts]))
# Kenarlar (cerceve, m): kuzey yolu bati kenari -13.4, dogu kenari 10.6; guney yolu bati -10.5, dogu 11.8
cw, ce = 2.6, -3.0                     # bati / dogu kol ekseni (b)
aW, aE = -14.5, 12.5                   # yan kollarin durma cizgisi (a)
bN = max(cw+3.2, ce+9.6)+0.7; bS = min(cw-9.6, ce-3.2)-0.8
def gec(A0, A1, b0, yon, t0, t1, m=10):
    # tek parca yumusak genisleme: yol kenari A0'da 3.2 m, A1'de 9.6 m (kosinus); bu dugum [t0,t1] parcasini cizer
    o = lambda t: 3.2+6.4*(1-math.cos(math.pi*t))/2
    ts = [t0+(t1-t0)*j/m for j in range(m+1)]
    return [(A0+(A1-A0)*t0, b0)] + [(A0+(A1-A0)*t, b0+yon*o(t)) for t in ts] + [(A0+(A1-A0)*t1, b0)]
# --- 108. Cadde (bati): giris serit(ler)i eksenin guneyinde, cikis kuzeyinde
nod('1298518675', -42, cw).set('radius', '1')
A = (115.90, 238.10); x, y = Wp(-42, cw)
r.find("edge[@id='114689655#7']").set('shape', f([A, (x, y)])); r.find("edge[@id='-114689655#9']").set('shape', f([(x, y), A]))
sek('443238636#0', [(-42, cw), (-38, cw)])
nsek(nod('13668394737', -34, cw), gec(-38, aW-7, cw, -1, 0, 0.497))
sek('B_tek', [(-29.8, cw), (-29.7, cw)])
nsek(nod('B_tek', -25, cw), gec(-38, aW-7, cw, -1, 0.503, 1))
sek('443238636#1', [(aW-7, cw), (aW, cw)])
sek('114689654#1', [(aW, cw), (-42, cw)])
# --- 160. Cadde (dogu): giris serit(ler)i eksenin kuzeyinde, cikis guneyinde
nod('1298338938', 32.6, ce)
sek('-1066990193#0', [(73.9, 6.9), (32.5, ce)]) if False else None
sek('D_tek', [(28.2, ce), (28.1, ce)])
nsek(n.find("node[@id='1298338938']"), [(36.8, ce-3.2)] + gec(36.8, aE+7, ce, +1, 0, 0.497)[1:-1] + [(28.2, ce-3.2)])
nsek(nod('D_tek', 24, ce), gec(36.8, aE+7, ce, +1, 0.503, 1))
sek('1525542980#0', [(aE+7, ce), (aE, ce)])
sek('114667572#0', [(aE, ce), (28.2, ce)])
# --- Kavsak alani: durma cizgileri + dort kosede yuvarlak donus (kontrol noktasi iki yol kenarinin kesisimi)
R0 = 4.0
def kose(p, k, q, m=8): return [((1-t)**2*p[0]+2*(1-t)*t*k[0]+t*t*q[0], (1-t)**2*p[1]+2*(1-t)*t*k[1]+t*t*q[1]) for t in [j/m for j in range(m+1)]]
ust_b, ust_d = cw+3.2, ce+9.6; alt_b, alt_d = cw-9.6, ce-3.2
poly = ([(-13.4, bN), (10.6, bN)] + kose((10.6, bN+R0), (10.6, ust_d), (aE+R0, ust_d)) + [(aE, ust_d), (aE, alt_d)]
        + kose((aE+R0, alt_d), (11.8, alt_d), (11.8, bS-R0)) + [(11.8, bS), (-10.5, bS)]
        + kose((-10.5, bS-R0), (-10.5, alt_b), (aW-R0, alt_b)) + [(aW, alt_b), (aW, ust_b)]
        + kose((aW-R0, ust_b), (-13.4, ust_b), (-13.4, bN+R0)))
n.find("node[@id='Otogar']").set('shape', f([Wp(*p) for p in poly]))
# Uzak yollar yan kola yumusak yayla baglanir (koseli kirilma yok)
def kub(a, b, ta, tb, k=10, g=0.4):
    Lb = math.dist(a, b)*g; p1 = (a[0]+ta[0]*Lb, a[1]+ta[1]*Lb); p2 = (b[0]-tb[0]*Lb, b[1]-tb[1]*Lb)
    return [((1-t)**3*a[0]+3*(1-t)**2*t*p1[0]+3*(1-t)*t*t*p2[0]+t**3*b[0], (1-t)**3*a[1]+3*(1-t)**2*t*p1[1]+3*(1-t)*t*t*p2[1]+t**3*b[1]) for t in [j/k for j in range(k+1)]]
uw = ((Wp(-42, cw)[0]-A[0]), (Wp(-42, cw)[1]-A[1])); _u = math.hypot(*uw); uw = (uw[0]/_u, uw[1]/_u)
Bw = (A[0]+uw[0]*(_u-45), A[1]+uw[1]*(_u-45))          # yay baslangici: dugumden 45 m once
yw = [A] + kub(Bw, Wp(-42, cw), uw, hh, 12)
r.find("edge[@id='114689655#7']").set('shape', f(yw)); r.find("edge[@id='-114689655#9']").set('shape', f(yw[::-1]))
F = (392.65, 368.45); Pe = Wp(36.8, ce); ue = (F[0]-Pe[0], F[1]-Pe[1]); _e = math.hypot(*ue); ue = (ue[0]/_e, ue[1]/_e)
ye = kub(Pe, F, hh, ue, 10, 0.45)
r.find("edge[@id='1066990193#0']").set('shape', f(ye)); r.find("edge[@id='-1066990193#0']").set('shape', f(ye[::-1]))
r.write('ham.edg.xml'); n.write('ham.nod.xml')

# v12 (2026-12-24): yan yollar kendi gercek dogrultularinda kavsaga kadar DUZ ve egik gelir (S kivrimi yok);
# v11'in dar kavsak alani ve yuvarlak koseleri korunur; cep genislemesi tek, uzun, duz incelme.
r = E.parse('ham.edg.xml'); n = E.parse('ham.nod.xml')
def fr(p): return ((p[0]-O[0])*hh[0]+(p[1]-O[1])*hh[1], (p[0]-O[0])*vv[0]+(p[1]-O[1])*vv[1])
def kol_c(S, far):
    d = (far[0]-S[0], far[1]-S[1]); l = math.hypot(*d); d = (d[0]/l, d[1]/l); rn = (-d[1], d[0])
    if (rn[0]*(-d[1])+0) == 0: pass
    return lambda s, o=0: (S[0]+d[0]*s+o*(d[1]*-1)*-1*0+o*rn[0], S[1]+d[1]*s+o*rn[1]), l
A = (115.90, 238.10); F = (392.65, 368.45)
# Suleyman Demirel Cd. orta refuj 5,0 m (kuzey) ve 6,4 m (guney) -> 1,5 m: gidis ve gelis yollari kavsakta birbirine yaklasir,
# uzak uclar sabit (kaydirma uzakliga gore azalir, yol yine duz)
REF = 0.8
dN = (5.0-REF)/2; dS = (6.4-REF)/2
def kaydir(i, da, bas_uzak=True, tam=False):
    e = r.find(f"edge[@id='{i}']"); p = [tuple(map(float, x.split(','))) for x in e.get('shape').split()]
    if not bas_uzak: p = p[::-1]
    Ltop = sum(math.dist(p[k], p[k+1]) for k in range(len(p)-1)); acc = 0; q = [p[0] if not tam else (p[0][0]+hh[0]*da, p[0][1]+hh[1]*da)]
    for k in range(1, len(p)):
        acc += math.dist(p[k-1], p[k]); w = 1 if tam else acc/Ltop
        q.append((p[k][0]+hh[0]*da*w, p[k][1]+hh[1]*da*w))
    if not bas_uzak: q = q[::-1]
    e.set('shape', f(q)); return q
kaydir('1481716074#14', +dN)                      # kuzey giris (uzak bas -> kavsak)
kaydir('1525542981#1', -dN, tam=True)             # kuzey cikis kisa parca: tamamen
q = kaydir('1525542981#1b', -dN, bas_uzak=False)  # kuzey cikis devami: Db'de tam, uzakta sifir
x, y = q[0]; n.find("node[@id='D_birles']").set('x', f'{x:.2f}'); n.find("node[@id='D_birles']").set('y', f'{y:.2f}')
kaydir('1481716073#6', -dS)                       # guney giris
kaydir('1481716074#18', +dS, bas_uzak=False)      # guney cikis
NW_, NE_, SW_, SE_ = -13.4+dN, 10.6-dN, -10.5+dS, 11.8-dS   # yol kenarlari (a)
def yerlestir(a0, c, far, kos):
    # durma cizgisi ortasini, kol koseleri kuzey/guney yolu kenarlarina degmeyecek sekilde disari kaydir
    a = a0
    for _ in range(200):
        C, l = kol_c(Wp(a, c), far)
        if kos(C): return a, C, l
        a += -0.1 if a0 < 0 else 0.1
    raise SystemExit('yerlesmedi')
# giris seritleri: gelis yonunun sagi (o>0); bati kolda guney, dogu kolda kuzey
aW, CW, LW = yerlestir(-6.0, cw, A, lambda C: fr(C(0, -3.2))[0] <= NW_+0.3 and fr(C(0, 9.6))[0] <= SW_+0.3)
aE, CE, LE = yerlestir(5.0, ce, F, lambda C: fr(C(0, 9.6))[0] >= NE_-0.3 and fr(C(0, -3.2))[0] >= SE_-0.3)
# kontrol: o>0 bati kolda guneye mi
assert fr(CW(0, 5))[1] < fr(CW(0, 0))[1] and fr(CE(0, 5))[1] > fr(CE(0, 0))[1]
P = lambda pts: f(pts)
def setsh(i, pts): r.find(f"edge[@id='{i}']").set('shape', P(pts))
def setn(i, pos, poly=None):
    d = n.find(f"node[@id='{i}']"); d.set('x', f'{pos[0]:.2f}'); d.set('y', f'{pos[1]:.2f}'); d.attrib.pop('radius', None); d.attrib.pop('shape', None)
    if poly: d.set('shape', P(poly))
LT0, LT1, LQ = 7.0, 27.0, 31.0          # incelme 7-27 m (tek dogru), kol dugumu 31 m
oo = lambda s: 9.6 - 6.4*(s-LT0)/(LT1-LT0)
for C, ln, far, ids, cikis_yon in [(CW, LW, A, ('443238636#1', 'B_tek', '13668394737', 'B_tek', '443238636#0', '1298518675', '114689654#1'), 0),
                                   (CE, LE, F, ('1525542980#0', 'D_tek', '1298338938', 'D_tek', None, '1298338938', '114667572#0'), 1)]:
    cep, tek_e, n1, n2, gir, kn, cik = ids
    setsh(cep, [C(LT0), C(0)])
    setsh(tek_e, [C(17.1), C(16.9)])
    setn(n2, C(12), [C(16.9), C(16.9, oo(16.9)), C(LT0, 9.6), C(LT0)])
    if cikis_yon == 0:
        setn(n1, C(22), [C(LT1), C(LT1, 3.2), C(17.1, oo(17.1)), C(17.1)])
        setsh(gir, [C(LQ), C(LT1)]); setn(kn, C(LQ)); n.find(f"node[@id='{kn}']").set('radius', '1')
        setsh(cik, [C(0), C(LQ)])
        setsh('114689655#7', [far, C(LQ)]); setsh('-114689655#9', [C(LQ), far])
    else:
        setn(n1, C(22), [C(LT1, -3.2), C(LT1, 3.2), C(17.1, oo(17.1)), C(17.1, -3.2)])
        setsh(cik, [C(0), C(17.1)])
        setsh('-1066990193#0', [far, C(LT1)]); setsh('1066990193#0', [C(LT1), far])
# kavsak alani: durma cizgileri + yuvarlak koseler
def kes(p1, d1, p2, d2):
    den = d1[0]*d2[1]-d1[1]*d2[0]; t = ((p2[0]-p1[0])*d2[1]-(p2[1]-p1[1])*d2[0])/den
    return (p1[0]+d1[0]*t, p1[1]+d1[1]*t)
def dir_(C): p, q = C(0), C(1); return (q[0]-p[0], q[1]-p[1])
K_NW = kes(Wp(NW_, 0), vv, CW(0, -3.2), dir_(CW)); K_NE = kes(Wp(NE_, 0), vv, CE(0, 9.6), dir_(CE))
K_SW = kes(Wp(SW_, 0), vv, CW(0, 9.6), dir_(CW)); K_SE = kes(Wp(SE_, 0), vv, CE(0, -3.2), dir_(CE))
bN = max(fr(K_NW)[1], fr(K_NE)[1]) + 0.5; bS = min(fr(K_SW)[1], fr(K_SE)[1]) - 0.5
R0 = 4.0
def q2(p, k, q, m=8): return [((1-t)**2*p[0]+2*(1-t)*t*k[0]+t*t*q[0], (1-t)**2*p[1]+2*(1-t)*t*k[1]+t*t*q[1]) for t in [j/m for j in range(m+1)]]
poly = ([Wp(NW_, bN), Wp(NE_, bN)] + q2(Wp(NE_, max(bN, fr(K_NE)[1]) + R0), K_NE, CE(R0, 9.6)) + [CE(0, 9.6), CE(0, -3.2)]
        + q2(CE(R0, -3.2), K_SE, Wp(SE_, min(bS, fr(K_SE)[1]) - R0)) + [Wp(SE_, bS), Wp(SW_, bS)]
        + q2(Wp(SW_, min(bS, fr(K_SW)[1]) - R0), K_SW, CW(R0, 9.6)) + [CW(0, 9.6), CW(0, -3.2)]
        + q2(CW(R0, -3.2), K_NW, Wp(NW_, max(bN, fr(K_NW)[1]) + R0)))
n.find("node[@id='Otogar']").set('shape', P(poly))
r.write('ham.edg.xml'); n.write('ham.nod.xml')
print('v12 aW', round(aW, 1), 'aE', round(aE, 1), 'bN', round(bN, 1), 'bS', round(bS, 1))

# Kuzey ve guney yollari kavsak kenarina (bN/bS) kadar gelsin: dur cizgisi yaninda orta refuj girintisi kalmasin
r = E.parse('ham.edg.xml')
for i, gelen, bb in [('1481716074#14', True, bN), ('1525542981#1', False, bN), ('1481716073#6', True, bS), ('1481716074#18', False, bS)]:
    e = r.find(f"edge[@id='{i}']"); p = [tuple(map(float, x.split(','))) for x in e.get('shape').split()]
    if not gelen: p = p[::-1]
    a, b = p[-2], p[-1]; fa, fb = fr(a), fr(b)
    t = (bb - fa[1]) / (fb[1] - fa[1]); son = (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
    p = p[:-1] + [son]
    if not gelen: p = p[::-1]
    e.set('shape', f(p))
r.write('ham.edg.xml')

# v14 (2026-12-26): kuzey ve guney cikis yollari giris yollarina paralel ve duz; kuzeyde ara dugum (D_birles) kaldirildi
r = E.parse('ham.edg.xml'); n = E.parse('ham.nod.xml')
def shp(i): return [tuple(map(float, x.split(','))) for x in r.find(f"edge[@id='{i}']").get('shape').split()]
xinN = fr(shp('1481716074#14')[-1])[0]; xinS = fr(shp('1481716073#6')[-1])[0]
xN = xinN + 2*3.15 + REF + 3.2; xS = xinS - 1.5*3.15 - REF - 3.2   # sekil cizgisi yol ortasi
uzakN = shp('1525542981#1b')[-1]
k = r.find("edge[@id='1525542981#1']"); k.set('to', '13599415921')
def xat(i, b):
    P = [fr(p) for p in shp(i)]
    for a, c in zip(P, P[1:]):
        if min(a[1], c[1]) <= b <= max(a[1], c[1]): return a[0]+(c[0]-a[0])*(b-a[1])/(c[1]-a[1])
dN60 = xat('1481716074#14', 60) - xinN; dS55 = xat('1481716073#6', -55) - xinS
k.set('shape', f([Wp(xN, bN), Wp(xN+dN60, 60), uzakN]))
R = r.getroot(); R.remove(r.find("edge[@id='1525542981#1b']"))
n.getroot().remove(n.find("node[@id='D_birles']"))
r.find("edge[@id='1481716074#18']").set('shape', f([Wp(xS, bS), Wp(xS+dS55, -55)]))
d = n.find("node[@id='13668394741']"); x, y = Wp(xS+dS55, -55); d.set('x', f'{x:.2f}'); d.set('y', f'{y:.2f}')
p20 = shp('1481716074#20'); r.find("edge[@id='1481716074#20']").set('shape', f([Wp(xS+dS55, -55)] + [p for p in p20 if fr(p)[1] < -70]))
r.write('ham.edg.xml'); n.write('ham.nod.xml')
print('v14 xinN', round(xinN, 2), 'xN', round(xN, 2), 'xinS', round(xinS, 2), 'xS', round(xS, 2))
