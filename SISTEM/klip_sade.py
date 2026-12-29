"""Sade slayt klipleri: 4 s tek cumlelik giris karti, sonra saldirisiz ve saldirili ayni tohum (1), ayni an yan yana.
1,5x hiz, tek buyuk sayi, tek cerceve, anlamli arac renkleri, sonda 3 s donma.
Kareler sumo-gui kaydindan (KAYIT=1, GORUS ile yakin kadraj, aracRenk yalniz gosterim; gunlukler s1 ile birebir ayni),
sayilar RSU'nun canli.jsonl kaydindan.  Kullanim: python klip_sade.py <saldiri> <normal_canli> <saldiri_canli> <kirp x0,y0,x1,y1> <kutu> <kutu yazisi> <dur cizgisi x0,y0,x1,y1>"""
import json, subprocess, shutil, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
K = Path(__file__).resolve().parent.parent; OUT = K / 'VIDEOLAR'
F = '/System/Library/Fonts/Supplemental/Arial.ttf'; FB = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
ft = lambda n, b=False: ImageFont.truetype(FB if b else F, n)
ffmpeg = '/opt/homebrew/bin/ffmpeg'
YESIL, SARI, TURUNCU, KIRMIZI, MAVI, GRI = (40, 200, 60), (255, 220, 0), (255, 120, 0), (230, 30, 30), (40, 110, 255), (150, 150, 150)
CERCEVE = (0, 150, 255)
# 108. Cadde yaklasimi: dur cizgisi 443238636#1 sonu, yon kavsaktan disari; yolun 200 m'si, tum seritler (cep ve serbest sag dahil)
P0, YON = (308.74, 353.16), (-6.01 / 7.0, -3.59 / 7.0)
def yolda_duran(o):
    n = 0
    for x, y, v, _ in o['kare']['araclar']:
        dx, dy = x - P0[0], y - P0[1]; s = dx * YON[0] + dy * YON[1]; l = abs(dx * YON[1] - dy * YON[0])
        if -3 <= s <= 200 and l < 12 and v < 0.5: n += 1   # turuncu renkle ayni esik (0,5 m/s)
    return n
TANIM = {
 'sybil': dict(ad='Sybil saldırısı', renk=(99, 102, 172), p=(1060, 1084),
     cumle='Sahte araçlar yüzünden ışık yanlış yöne yeşil kalıyor, yan yol bekliyor.',
     sayi=yolda_duran, etiket='araç bu yolda bekliyor',
     lejant=[(SARI, 'giden araç'), (TURUNCU, 'duran araç'), (KIRMIZI, 'sahte araç')], hayalet=True),
 'replay': dict(ad='Replay saldırısı', renk=(187, 138, 40), p=(1172, 1200),
     cumle='Eski tehlike uyarısı tekrar gönderiliyor, araçlar boşuna yavaşlıyor.',
     sayi=yolda_duran, etiket='araç bu yolda bekliyor',
     lejant=[(SARI, 'giden araç'), (TURUNCU, 'duran araç'), (MAVI, 'boşuna yavaşlayan araç')]),
 'ddos': dict(ad='DDoS saldırısı', renk=(206, 104, 72), p=(770, 788),
     cumle='Sahte mesajlar kanalı dolduruyor, RSU araçları göremiyor.',
     sayi=lambda o: o['renk']['gormeyen100'], etiket='aracı RSU göremiyor',
     lejant=[(YESIL, 'RSU görüyor'), (GRI, 'RSU göremiyor'), (SARI, 'diğer giden araç'), (TURUNCU, 'diğer duran araç')]),
}
W, PW, UST, ALT = 1920, 950, 170, 70
def canli(d):
    rows = {}
    for line in (d / 'canli.jsonl').open():
        try: o = json.loads(line); o['olcum']
        except (KeyError, ValueError): continue
        o.update(o['olcum']); rows[int(o['t'])] = o
    return rows
def kart(tan, H):
    im = Image.new('RGB', (W, H), 'white'); g = ImageDraw.Draw(im)
    g.rectangle((0, 0, W, 14), fill=tan['renk'])
    g.text((W // 2, H // 2 - 130), tan['ad'], font=ft(64, True), fill=tan['renk'], anchor='mm')
    kel, sat = tan['cumle'].split(), ['']
    for k in kel:
        if g.textlength((sat[-1] + ' ' + k).strip(), font=ft(72, True)) > W - 260: sat.append(k)
        else: sat[-1] = (sat[-1] + ' ' + k).strip()
    for j, s in enumerate(sat): g.text((W // 2, H // 2 + j * 96), s, font=ft(72, True), fill=(25, 25, 25), anchor='mm')
    return im
def panel(d, t10, kirp, kutu, kutuYazi, hayalet, isik):
    im = Image.open(d / f'k{t10:05d}.png').convert('RGB').crop(kirp)
    s = PW / im.width; im = im.resize((PW, round(im.height * s)), Image.LANCZOS); g = ImageDraw.Draw(im)
    x0, y0, x1, y1 = [round(v * s) for v in kutu]
    g.rounded_rectangle((x0, y0, x1, y1), radius=14, outline=CERCEVE, width=6)
    w = g.textlength(kutuYazi, font=ft(34, True)); g.rounded_rectangle((x0, y0 - 46, x0 + w + 72, y0), radius=8, fill=CERCEVE)
    g.text((x0 + 12, y0 - 23), kutuYazi, font=ft(34, True), fill='white', anchor='lm')
    cx = x0 + w + 46; g.ellipse((cx - 16, y0 - 39, cx + 16, y0 - 7), fill=isik, outline='white', width=3)   # bu kolun trafik isigi
    if hayalet:
        a = np.asarray(im).astype(int); m = (abs(a[..., 0] - 230) < 25) & (a[..., 1] < 70) & (a[..., 2] < 70)
        ys, xs = np.nonzero(m)
        if len(xs) > 30:
            j = int(np.argmin(abs(ys - np.median(ys)))); bx, by = int(xs[j]), int(ys[j])   # ortadaki hayalet
            tx = min(bx + 90, PW - 230); ty = by
            g.line((tx, ty, bx + 6, by), fill=KIRMIZI, width=5)
            w = g.textlength('sahte araç', font=ft(34, True))
            g.rounded_rectangle((tx, ty - 24, tx + w + 20, ty + 24), radius=8, fill=KIRMIZI)
            g.text((tx + 10, ty), 'sahte araç', font=ft(34, True), fill='white', anchor='lm')
    return im
ISIK_ONCEKI = {}
def cizgi_isik(d, t10, seg):
    # isik noktasi gunlukten degil, ayni SUMO karesindeki dur cizgisinin renginden: goruntuyle her zaman ayni an
    (x0, y0, x1, y1) = seg
    a = np.asarray(Image.open(d / f'k{t10:05d}.png').convert('RGB')).astype(int)
    say = {'y': 0, 'k': 0, 's': 0}
    for i in range(41):
        x = round(x0 + (x1 - x0) * i / 40); y = round(y0 + (y1 - y0) * i / 40)
        for dx in (-2, -1, 0, 1, 2):
            for dy in (-2, -1, 0, 1, 2):
                c = a[y + dy, x + dx]
                if c[1] > 150 and c[0] < 60 and c[2] < 60: say['y'] += 1
                elif c[0] > 200 and c[1] < 40 and c[2] < 40: say['k'] += 1
                elif c[0] > 200 and c[1] > 235 and c[2] < 40: say['s'] += 1
    en = max(say, key=say.get)
    if say[en] < 4: en = ISIK_ONCEKI.get(d, 'k')
    ISIK_ONCEKI[d] = en
    return {'y': (30, 200, 60), 'k': (230, 30, 30), 's': (255, 200, 0)}[en]
def tam(atk, tan, rn, ra, dn, da, t10, kirp, kutu, kutuYazi, H, kolFaz):
    t = t10 // 10
    im = Image.new('RGB', (W, H), 'white'); g = ImageDraw.Draw(im)
    for j, (ad, renk, d, r, hay) in enumerate([('Saldırısız', (22, 125, 128), dn, rn, False), (tan['ad'], tan['renk'], da, ra, tan.get('hayalet'))]):
        x = j * (W - PW)
        g.rectangle((x, 0, x + PW, 10), fill=renk)
        g.text((x + 22, 26), ad, font=ft(44, True), fill=renk)
        n = str(tan['sayi'](r[t])); g.text((x + 22, 84), n, font=ft(84, True), fill=(20, 20, 20))
        g.text((x + 40 + g.textlength(n, font=ft(84, True)), 120), tan['etiket'], font=ft(44), fill=(20, 20, 20), anchor='lm')
        isik = cizgi_isik(d, t10, kolFaz)
        im.paste(panel(d, t10, kirp, kutu, kutuYazi, hay, isik), (x, UST))
    x = W // 2 - sum(70 + g.textlength(y, font=ft(32)) for _, y in tan['lejant']) // 2; y = H - ALT // 2
    for c, yazi in tan['lejant']:
        g.rounded_rectangle((x, y - 14, x + 40, y + 14), radius=6, fill=c); g.text((x + 52, y), yazi, font=ft(32), fill=(40, 40, 40), anchor='lm')
        x += 70 + g.textlength(yazi, font=ft(32))
    return im
def yap(atk, dn, da, kirp, kutu, kutuYazi, kolFaz):
    tan = TANIM[atk]; rn, ra = canli(dn), canli(da)
    H = UST + round((kirp[3] - kirp[1]) * PW / (kirp[2] - kirp[0])) + ALT; H += H % 2
    tmp = OUT / f'_sade_{atk}'; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    fps = 7.5   # 0,2 s kareler, 1,5x hiz
    kareler = []   # giris karti yok
    p0, p1 = tan['p']
    for t10 in range(p0 * 10, p1 * 10 + 1, 2): kareler.append(tam(atk, tan, rn, ra, dn, da, t10, kirp, kutu, kutuYazi, H, kolFaz))
    kareler += [kareler[-1]] * round(3 * fps)
    for i, k in enumerate(kareler): k.save(tmp / f'{i:04d}.png')
    kareler[-1].save(OUT / f'klip_{atk}_sade_kare.png')
    subprocess.run([ffmpeg, '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', str(tmp / '%04d.png'), '-vf', 'fps=30',
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', str(OUT / f'klip_{atk}_sade.mp4')], check=True)
    shutil.rmtree(tmp)
    print(atk, len(kareler), 'kare', f'{len(kareler) / fps:.1f} s')
if __name__ == '__main__':
    atk = sys.argv[1]; dn, da = Path(sys.argv[2]), Path(sys.argv[3])
    kirp = tuple(map(int, sys.argv[4].split(','))); kutu = tuple(map(int, sys.argv[5].split(','))); yazi = sys.argv[6]
    yap(atk, dn, da, kirp, kutu, yazi, tuple(map(int, sys.argv[7].split(','))))   # 7: kutudaki kolun dur cizgisi, karede x0,y0,x1,y1
