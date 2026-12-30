#!/usr/bin/env python3
"""Рілс-цитата: фото Лариси + текст, що змінюється, + тиха музика (синтезована, без чужих прав).

    python3 tools/quote-reel.py <назва> <папка>          -> <папка>/<назва>.mp4 (1080x1920)
    python3 tools/quote-reel.py <назва> <папка> --stills -> лише кадри для перевірки

Шрифти (QUOTE_FONTS, типово /tmp/w): P.ttf = Playfair Display, M.ttf = Montserrat (google/fonts).
"""
import os, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(os.environ.get("QUOTE_FONTS", "/tmp/w"))
W, H, FPS, SR = 1080, 1920, 30, 48000
INK, ACC = (84, 32, 18), (168, 62, 24)
LIGHT, LIGHT_ACC = (255, 255, 255), (255, 214, 150)  # на темному тлі відео
SHADE = 0.62  # яскравість відео під світлим текстом
FADE = 0.6

# рядок: (текст, розмір, акцент?);  сцена: (початок, кінець, рядки);  кінець None = до кінця відео
REELS = {
    "hodi-navchatysia": dict(
        photo="larysa-45", scale=1.1, x=187, strip=(100, 100), zoom=(560, 1100), dur=13.5, y=190,
        source=[],
        scenes=[
            (0, 9.0, [("Я собі казала:", 76, 0), ("годі навчатися", 92, 1)]),
            (1.4, 9.0, [None] * 2 + [("", 34, 0), ("Особистий бренд", 66, 0)]),
            (2.8, 9.0, [None] * 3 + [("", 25, 0), ("Розвиток особистості", 66, 0)]),
            (4.2, 9.0, [None] * 4 + [("", 16, 0), ("Нейропсихологія", 66, 0)]),
            (5.6, 9.0, [None] * 5 + [("", 7, 0), ("Англійська і французька", 66, 0)]),
            (9.0, None, [("Ось так у мене", 76, 0), ("виглядає «годі»", 92, 1), ("", 40, 0),
                         ("А чого хочете", 66, 0), ("навчитися ви?", 66, 0)]),
        ]),
    "psykhopatolohiia": dict(
        photo="larysa-171", scale=1.2, x=353, strip=(300, 390), zoom=(594, 1000), dur=17.0, y=250,
        source=["Джеймс Холліс, «Міфологеми»"],
        scenes=[
            (0, 5.2, [("Етимологічно слово", 52, 0), ("«психопатологія»", 92, 1), ("означає", 52, 0),
                      ("«вираження", 80, 1), ("страждання душі»", 80, 1)]),
            (5.2, 10.4, [("Жоден з нас", 84, 1), ("не може судити про те,", 64, 0),
                         ("що вимотує і мучить", 64, 0), ("чужу душу.", 84, 1)]),
            (10.4, None, [("Щоб побачити поранену душу,", 58, 1), ("не обов’язково відвідувати", 54, 0),
                          ("в’язницю чи психіатричну", 54, 0), ("лікарню, — її можна", 54, 0),
                          ("знайти скрізь.", 84, 1)]),
        ]),
    "vseredynu-sebe": dict(
        photo="larysa-29", scale=1.0, x=60, strip=(250, 640), zoom=(560, 1130), dur=10.5, y=215,
        source=["Карл Ґустав Юнґ, з листа 1960 року", "Цит. за: Джеймс Холліс, «Міфологеми»"],
        scenes=[
            (0, None, [("«Той, хто падає", 76, 0), ("з даху чи стелі", 76, 0), ("християнського храму,", 76, 0)]),
            (2.6, None, [None, None, None, ("падає", 76, 1), ("всередину себе»", 100, 1)]),
        ]),
    # версії для пробних рілсів: ті самі цитати, інше фото, початок, рух камери й музика
    "psykhopatolohiia-proba": dict(
        photo="larysa-46", scale=1.1, x=130, strip=(100, 120), zoom=(560, 1100), dur=12.0, y=270,
        zoom_out=True, shift=2,
        source=["Джеймс Холліс, «Міфологеми»"],
        scenes=[
            (0, 5.2, [("Жоден з нас", 88, 1), ("не може судити про те,", 66, 0),
                      ("що вимотує і мучить", 66, 0), ("чужу душу.", 88, 1)]),
            (5.2, None, [("Етимологічно слово", 52, 0), ("«психопатологія»", 92, 1), ("означає", 52, 0),
                         ("«вираження", 80, 1), ("страждання душі»", 80, 1)]),
        ]),
    # власні цитати Лариси з ефірів (слова звірено зі звуком); тло може бути і її відео
    "bilshe-nizh-vdova": dict(
        photo="larysa-23", scale=1.15, x=100, strip=(300, 600), zoom=(560, 1150), dur=9.0, y=230,
        source=["Лариса Рибик, з прямого ефіру"],
        scenes=[
            (0, None, [("Я більше,", 74, 0), ("ніж дружина.", 74, 0)]),
            (1.8, None, [None, None, ("Я більше,", 74, 0), ("ніж вдова.", 100, 1)]),
            (3.8, None, [None] * 4 + [("", 38, 0), ("Я більше, ніж донька.", 74, 0)]),
        ]),
    "shliakh-poruch": dict(
        video="9320-lisova-doroha", dur=13.0, y=330, light=True, shift=1,
        source=["Лариса Рибик, з прямого ефіру"],
        scenes=[
            (0, 6.0, [("Я не можу змінити", 82, 0), ("цю темряву.", 104, 1), ("Я не можу", 82, 0),
                      ("відмінити втрату.", 104, 1)]),
            (6.0, None, [("Але я ось цей шлях", 82, 0), ("можу пройти", 82, 0), ("поруч з тобою.", 112, 1)]),
        ]),
    "svit-bez-mamy": dict(
        video="9319-pole-v-inei", dur=9.0, y=900, light=True, shift=2,
        source=["Лариса Рибик, з прямого ефіру"],
        scenes=[
            (0, None, [("Як світ", 84, 0), ("може існувати,", 84, 0), ("коли немає мами?", 104, 1)]),
            (3.6, None, [None] * 4 + [("А як жити", 76, 0), ("без неї далі?", 76, 0)]),
        ]),
    "vseredynu-sebe-proba": dict(
        photo="larysa-118", scale=1.2, x=190, strip=(350, 555), zoom=(560, 1100), dur=8.5, y=225,
        zoom_out=True, shift=2,
        source=["Карл Ґустав Юнґ, з листа 1960 року", "Цит. за: Джеймс Холліс, «Міфологеми»"],
        scenes=[
            (0, None, [("«Той, хто падає", 70, 0), ("з даху чи стелі", 70, 0), ("християнського храму,", 70, 0),
                       ("падає", 92, 1), ("всередину себе»", 100, 1)]),
        ]),
}


def font(name, size, weight):
    f = ImageFont.truetype(str(FONTS / name), size)
    f.set_variation_by_axes([weight])
    return f


def background(r):
    im = Image.open(ROOT / f"photos/lib/{r['photo']}.jpg").convert("RGB")
    im = im.resize((round(im.width * r["scale"]), round(im.height * r["scale"])), Image.LANCZOS)
    a, b = r["strip"]  # верхні a px стіни розтягуємо до b px, щоб було місце для тексту
    out = Image.new("RGB", (W, H))
    out.paste(im.crop((r["x"], 0, r["x"] + W, a)).resize((W, b), Image.BICUBIC), (0, 0))
    out.paste(im.crop((r["x"], a, r["x"] + W, a + H - b)), (0, b))
    return out


def video_frames(r, times):
    """Кадри відео assets/reels-bg/<video>.mp4 (1080x1920, 30 к/с), притемнені під текст."""
    p = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", str(ROOT / f"assets/reels-bg/{r['video']}.mp4"), "-t", str(r["dur"]),
         "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    times, n = iter(times), 0
    dark = [round(v * SHADE) for v in range(256)] * 3
    try:
        for t in times:
            while n <= round(t * FPS):
                buf = p.stdout.read(W * H * 3)
                assert len(buf) == W * H * 3, "відео коротше за рілс"
                n += 1
            yield Image.frombytes("RGB", (W, H), buf).point(dark)
    finally:
        p.kill()


def text_layer(lines, y, ink=INK, accent=ACC):
    lay = Image.new("RGBA", (W, H), ink + (0,))
    d = ImageDraw.Draw(lay)
    for i, ln in enumerate(lines):
        if ln is None:
            y += round(76 * 1.32)
            continue
        t, size, acc = ln
        f = font("P.ttf", size, 700 if acc else 500)
        assert d.textlength(t, font=f) < W - 110, t
        y += round(size * 1.32)
        d.text((W / 2, y), t, font=f, fill=(accent if acc else ink) + (255,), anchor="ms")
    return lay, y


def source_layer(lines, y, ink=INK):
    lay = Image.new("RGBA", (W, H), ink + (0,))
    d = ImageDraw.Draw(lay)
    for i, t in enumerate(lines):
        d.text((W / 2, y + i * 42), t, font=font("M.ttf", 30, 600), fill=ink + (255,), anchor="ms")
    return lay


def ease(t):
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)


def photo_frames(r, times):
    bg = background(r)
    cx, cy = r["zoom"]
    for t in times:
        p = t / r["dur"]
        k = 1 / (1 + 0.07 * (1 - p if r.get("zoom_out") else p))
        yield bg.transform((W, H), Image.AFFINE, (k, 0, cx * (1 - k), 0, k, cy * (1 - k)), Image.BICUBIC)


def frames(r, times):
    times = list(times)
    colors = (LIGHT, LIGHT_ACC) if r.get("light") else (INK, ACC)
    layers = []
    for s, e, lines in r["scenes"]:
        lay, bottom = text_layer(lines, r["y"], *colors)
        layers.append((s, e, lay, bottom))
    # джерело стоїть під найнижчим текстом і не рухається
    src = source_layer(r["source"], max(l[3] for l in layers) + 74, colors[0])
    for t, im in zip(times, (video_frames if "video" in r else photo_frames)(r, times)):
        for s, e, lay, _ in layers + [(0, None, src, 0)]:
            a = 1.0 if s == 0 else ease((t - s) / FADE)  # перший кадр одразу з текстом: він і є обкладинкою
            if e is not None:
                a *= 1 - ease((t - (e - FADE + 0.15)) / (FADE - 0.15))
            if a > 0:
                im.paste(lay, (0, 0), lay.getchannel("A").point(lambda v: round(v * a)))
        yield im


def music(dur, path, shift=0):
    n = int(dur * SR)
    mix = np.zeros(n + SR * 6)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)

    def add(start, sig):
        i = int(start * SR)
        sig = sig[: len(mix) - i]
        mix[i:i + len(sig)] += sig

    chords = [(45, 52, 60, 64, 71), (41, 53, 57, 64, 69), (48, 55, 60, 64, 67), (43, 50, 59, 62, 69)]
    bar, k = 4.4, 0
    while k * bar < dur:
        ch = chords[(k + shift) % 4]
        t = np.arange(int((bar + 2) * SR)) / SR
        env = np.minimum(t / 1.6, 1) * np.clip((bar + 2 - t) / 2, 0, 1)
        for m in ch[1:4]:
            for det in (-0.6, 0.6):
                add(k * bar, 0.035 * env * np.sin(2 * np.pi * (hz(m) + det) * t))
        t = np.arange(int(4 * SR)) / SR
        for j, m in enumerate((ch[0], ch[2], ch[3], ch[4], ch[3] + 12, ch[4])):
            f, tone = hz(m), 0
            for h, amp in ((1, 1), (2, .35), (3, .12), (4, .04)):
                tone = tone + amp * np.exp(-t * (0.9 + 0.7 * h)) * np.sin(2 * np.pi * f * h * t)
            add(k * bar + j * bar / 6, (0.16 if j else 0.2) * np.minimum(t / 0.012, 1) * tone)
        k += 1
    rng = np.random.default_rng(3)
    out = []
    L = len(mix) + SR * 3
    for _ in range(2):  # реверберація, трохи різна в лівому та правому каналах
        ir = rng.standard_normal(SR * 3) * np.exp(-np.arange(SR * 3) / SR * 2.4)
        ir = np.convolve(ir, np.ones(24) / 24, "same")
        ir /= np.sqrt((ir ** 2).sum())
        wet = np.fft.irfft(np.fft.rfft(mix, L) * np.fft.rfft(ir, L), L)[:n]
        out.append(mix[:n] + 0.45 * wet)
    st = np.stack(out, 1)
    ramp = np.ones(n)
    ramp[:int(.3 * SR)] = np.linspace(0, 1, int(.3 * SR))
    ramp[-int(1.8 * SR):] = np.linspace(1, 0, int(1.8 * SR)) ** 1.5
    st *= ramp[:, None]
    st *= 0.7 / np.abs(st).max()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())


def main():
    name, outdir = sys.argv[1], Path(sys.argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    r = REELS[name]
    if "--stills" in sys.argv:
        ts = [0.0] + [s + 1.5 for s, _, _ in r["scenes"][1:]]
        ims = list(frames(r, ts))
        sheet = Image.new("RGB", (540 * len(ims), 960))
        for i, im in enumerate(ims):
            sheet.paste(im.resize((540, 960)), (540 * i, 0))
        sheet.save(outdir / f"{name}-kadry.jpg", quality=90)
        return
    wav = outdir / f"{name}.wav"
    music(r["dur"], wav, r.get("shift", 0))
    p = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-i", str(wav), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high",
         "-level", "4.0", "-bf", "0", "-g", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
         "-use_editlist", "0", "-movflags", "+faststart", "-shortest", str(outdir / f"{name}.mp4")],
        stdin=subprocess.PIPE)
    for im in frames(r, (i / FPS for i in range(int(r["dur"] * FPS)))):
        p.stdin.write(im.tobytes())
    p.stdin.close()
    wav_ok = p.wait() == 0
    wav.unlink()
    sys.exit(0 if wav_ok else 1)


if __name__ == "__main__":
    main()
