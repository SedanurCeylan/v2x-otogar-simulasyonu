"""sumo-gui karelerine (840-1019 s) canli.jsonl olcumlerini yazar, tekil ve karsilastirma videolari uretir."""
import json, subprocess, shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
K = Path(__file__).resolve().parent.parent
OUT = K / 'VIDEOLAR'; TMP = OUT / '_kare'
F = '/System/Library/Fonts/Supplemental/Arial.ttf'; FB = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
fb, f, fs = ImageFont.truetype(FB, 30), ImageFont.truetype(F, 22), ImageFont.truetype(F, 17)
AD = {'normal': ('01_NORMAL', 'Saldırısız', (22, 125, 128)), 'sybil': ('02_SYBIL', 'Sybil saldırısı', (99, 102, 172)),
      'ddos': ('03_DDOS', 'DDoS saldırısı', (206, 104, 72)), 'replay': ('04_REPLAY', 'Replay saldırısı', (187, 138, 40))}
ffmpeg = '/opt/homebrew/bin/ffmpeg'
UST = 180   # ust bilgi seridi yuksekligi

def isle(a):
    klas, baslik, renk = AD[a]
    d = sorted((K / klas / 'SONUCLAR').glob('canli_*'), key=lambda p: p.stat().st_mtime)[-1]
    rows = {}
    for line in (d / 'canli.jsonl').open():
        try: o = json.loads(line)['olcum']
        except (KeyError, ValueError): continue
        rows[int(o['t'])] = o
    td = TMP / a; shutil.rmtree(td, ignore_errors=True); td.mkdir(parents=True)
    for i, p in enumerate(q for q in sorted(d.glob('k*.png')) if int(q.stem[1:]) % 10 == 0):
        t = int(p.stem[1:]) // 10
        o, o30 = rows[t], rows.get(t - 30, rows[t])
        im = Image.open(p).convert('RGB'); W, H = im.size
        c = Image.new('RGB', (W, H + UST), 'white'); c.paste(im, (0, UST)); g = ImageDraw.Draw(c)
        g.rectangle([0, 0, 12, UST], fill=renk)
        g.text((28, 10), baslik, font=fb, fill=renk)
        dur = 'karşılaştırma koşumu' if a == 'normal' else 'SALDIRI AKTİF (10–20. dk)'
        g.text((W - 20, 16), f"{t // 60:02d}:{t % 60:02d}  •  {dur}", font=f, fill=(60, 60, 60), anchor='ra')
        s1, s0 = o['sayac'], o30['sayac']
        gon = s1.get('mesru_gonderilen', 0) - s0.get('mesru_gonderilen', 0); al = s1.get('mesru_alinan', 0) - s0.get('mesru_alinan', 0)
        kayip = 100 * (1 - al / gon) if gon else 0
        gk, ak = o['gercek'].get('K', 0), o['algilanan'].get('K', 0)
        q = sum(o['bekleyen'].values())
        satir1 = f"Duran araç: {q}     Ortalama hız: {3.6 * o['hiz']:.0f} km/sa     Işık: {'kuzey–güney' if o['faz'] == 'A' else 'doğu–batı'} {'(sarı)' if o['sari'] else 'yeşil'}"
        satir2 = f"Kuzeyde gerçek araç {gk}, RSU'nun gördüğü {ak}     Son 30 s mesaj kaybı %{kayip:.0f}" + (f"     Sahte uyarıya inanan araç: {o['uyarili']}" if a == 'replay' else '')
        g.text((28, 62), satir1, font=f, fill=(30, 30, 30)); g.text((28, 98), satir2, font=f, fill=(30, 30, 30))
        if a == 'sybil' and 600 <= t < 1200:
            g.rectangle([28, 140, 56, 156], fill=(230, 30, 30))
            g.text((66, 136), 'Kırmızı kutu: hayalet araç. Sahte Sybil mesajında var, yolda gerçekte yok; RSU onu kuyrukta sayıyor.', font=f, fill=(30, 30, 30))
        g.text((W - 20, H + UST - 26), 'SUMO-GUI görüntüsü • Veins 5.3.1 + OMNeT++ 6.1 (802.11p) + SUMO 1.26 • tohum 1, trafik ×2,3', font=fs, fill=(90, 90, 90), anchor='ra')
        c.save(td / f'{i:04d}.png')
    subprocess.run([ffmpeg, '-y', '-loglevel', 'error', '-framerate', '4', '-i', str(td / '%04d.png'), '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2',
                    '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(OUT / f'{klas.lower()}_sumo.mp4')], check=True)

for a in AD: isle(a)
for a in ['sybil', 'ddos', 'replay']:
    subprocess.run([ffmpeg, '-y', '-loglevel', 'error', '-framerate', '4', '-i', str(TMP / 'normal' / '%04d.png'), '-framerate', '4', '-i', str(TMP / a / '%04d.png'),
                    '-filter_complex', '[0:v][1:v]hstack=inputs=2,scale=2400:-2', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                    str(OUT / f'karsilastirma_normal_{a}_sumo.mp4')], check=True)
subprocess.run([ffmpeg, '-y', '-loglevel', 'error'] + sum([['-framerate', '4', '-i', str(TMP / a / '%04d.png')] for a in AD], []) +
               ['-filter_complex', '[0:v][1:v][2:v][3:v]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0,scale=2400:-2', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-movflags', '+faststart', str(OUT / 'dort_senaryo_sumo.mp4')], check=True)
shutil.copy(TMP / 'sybil' / '0120.png', OUT / 'ornek_kare_sybil.png')
print('tamam')
