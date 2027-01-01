#!/usr/bin/env python3
"""«Психологія життя»: рілси й картинки «одне фото + фраза» в одному впізнаваному вигляді.

    python3 tools/zhyttia.py <назва|all> <папка> [--stills] [--inshi]
--stills: лише кадри для перевірки; --inshi: версія для TikTok/YouTube (без кодового слова).
Шрифти: QUOTE_FONTS (типово /tmp/w): P.ttf = Playfair Display, M.ttf = Montserrat.
Фото: scale, x (зсув обрізки), strip=(a, b): верхні a px стіни розтягуємо до b px під текст.
Або fade=(y, h): для фото з інтер'єром, фото починається з y і проступає за h px; dir = підпапка photos/.
Сцена: (початок, кінець, [(текст, розмір, акцент?)]); None = порожній рядок тієї ж висоти.
"""
import importlib.util, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("q", ROOT / "tools/quote-reel.py")
q = importlib.util.module_from_spec(spec); spec.loader.exec_module(q)
W, FPS = 1080, 30
NAVY, ACC, WALL = (30, 40, 66), (186, 82, 14), (232, 222, 211)
TEST = dict(cta=("Напишіть у коментарях ", "РЕСУРС", "і я надішлю тест"), cta_alt=("Тест безкоштовний, ", "5 хвилин"))  # вхід через тест на сайті
CTA_IG, CTA_ALT = ("Напишіть у коментарях ", "ЖИТТЯ", "і я надішлю програму"), ("Старт ", "14 січня 2027")

ITEMS = {
    # рілси 1080x1920
    "r1-kharakter": dict(photo="larysa-49", scale=1.1, x=80, strip=(60, 160), dur=10.0, shift=2, scenes=[
        (0, 5.0, [("«Такий у мене", 84, 0), ("характер».", 84, 0), ("А його можна", 84, 1), ("змінити?", 84, 1)]),
        (5.0, None, [("Подивимось, що", 74, 0), ("про це знає наука.", 74, 0), ("21 січня", 96, 1), ("вебінар о 15:00, онлайн", 60, 0)])]),
    "r2-ta-sama-sytuatsiia": dict(dir="lib-2026", photo="DSC09292", scale=0.84, x=5, top=90, fade=(760, 260), dur=12.0, shift=0, scenes=[
        (0, 6.4, [("Чому в одній і тій", 78, 0), ("самій ситуації", 78, 0)]),
        (1.4, 6.4, [None, None, ("один сміється,", 84, 1)]),
        (2.6, 6.4, [None, None, None, ("а другий не спить", 78, 0), ("ночами?", 78, 0)]),
        (6.4, None, [("Поговоримо про це", 76, 0), ("на першому вебінарі", 76, 0), ("14 січня", 104, 1), ("о 15:00, онлайн", 60, 0)])]),
    "r3-zaproshennia": dict(photo="larysa-23", scale=1.25, x=190, strip=(200, 430), dur=12.0, shift=2, scenes=[
        (0, 5.6, [("Цього року", 84, 0), ("я запрошую вас", 84, 0), ("говорити", 84, 0), ("про життя.", 104, 1)]),
        (5.6, None, [("45 тем за рік,", 80, 0), ("щочетверга.", 80, 0), ("Весь рік 99 €", 88, 1), ("до 13 січня включно", 58, 0)])]),
    "r4-ponedilok": dict(dir="lib-2026", photo="DSC_1160", scale=0.68, x=4, top=60, fade=(790, 4), dur=12.0, shift=0, scenes=[
        (0, 6.0, [("«Почну", 84, 0), ("з понеділка».", 84, 0)]),
        (2.0, 6.0, [None, None, ("Чому ми знову", 84, 1), ("відкладаємо?", 84, 1)]),
        (6.0, None, [("Як нарешті почати?", 78, 1), ("Це одна з 45 тем", 70, 0), ("«Психології життя»", 70, 0), ("щочетверга, онлайн", 56, 0)])]),
    "t1-test-resurs": dict(TEST, photo="larysa-209", scale=1.0, x=10, strip=(150, 510), dur=12.0, shift=2, scenes=[
        (0, 5.6, [("Зробили велику", 84, 0), ("справу.", 84, 0)]),
        (1.8, 5.6, [None, None, ("А думаєте про те,", 80, 1), ("чого не встигли?", 80, 1)]),
        (5.6, None, [("Скільки у вас ресурсу", 72, 0), ("на позитивне", 84, 1), ("мислення?", 84, 1), ("Тест: 20 тверджень", 58, 0)])]),
    # картинки 1080x1350
    "k1-do-sebe": dict(photo="larysa-45", scale=0.95, x=30, strip=(40, 40), h=1350, scenes=[
        (0, None, [("Чому до подруги", 84, 0), ("ми добрі,", 84, 0), ("а до себе ні?", 92, 1), ("", 14, 0), ("Про це говоримо", 52, 0), ("в «Психології життя»", 52, 0)])]),
    "k2-yak-krashche": dict(photo="larysa-194", scale=0.9, x=0, strip=(180, 640), h=1350, scenes=[
        (0, None, [("Чому ми знаємо,", 84, 0), ("як краще, а робимо", 84, 0), ("по-старому?", 92, 1), ("", 14, 0), ("Про це говоримо", 52, 0), ("в «Психології життя»", 52, 0)])]),
    "k3-rik": dict(photo="larysa-90", scale=0.92, x=10, strip=(120, 330), h=1350, scenes=[
        (0, None, [("Подаруйте собі", 84, 0), ("рік розмов", 84, 0), ("про життя", 104, 1), ("", 14, 0), ("45 вебінарів за 99 € до 13 січня", 48, 0)])]),
    "k4-ostannii-den": dict(photo="larysa-146", scale=1.45, x=420, top=205, strip=(80, 130), h=1350, scenes=[
        (0, None, [("Сьогодні", 88, 0), ("останній день,", 88, 0), ("коли рік вебінарів", 72, 0), ("коштує 99 €", 104, 1)])]),
    "t2-test-pokhvala": dict(TEST, photo="larysa-120", scale=1.5, x=430, top=130, strip=(300, 360), h=1350, scenes=[
        (0, None, [("Коли ви востаннє", 84, 0), ("похвалили себе?", 88, 1), ("", 14, 0), ("Тест на 5 хвилин: скільки у вас", 46, 0), ("ресурсу на позитивне мислення", 46, 0)])]),
}


def background(r, H):
    im = Image.open(ROOT / f"photos/{r.get('dir', 'lib')}/{r['photo']}.jpg").convert("RGB")
    im = im.resize((round(im.width * r["scale"]), round(im.height * r["scale"])), Image.LANCZOS)
    im = im.crop((0, r.get("top", 0), im.width, im.height))
    if "fade" in r:  # фото з інтер'єром: зверху світле тло серії, фото плавно проступає нижче
        y, h = r["fade"]
        out = Image.new("RGB", (W, H), WALL)
        mask = Image.new("L", (1, H), 0)
        for j in range(H): mask.putpixel((0, j), round(255 * q.ease((j - y) / h)))
        ph = Image.new("RGB", (W, H), WALL); ph.paste(im.crop((r["x"], 0, r["x"] + W, H - y)), (0, y))
        assert im.height >= H - y and r["x"] + W <= im.width, im.size
        out.paste(ph, (0, 0), mask.resize((W, H)))
        return out
    a, b = r["strip"]
    assert im.height - a + b >= H and r["x"] + W <= im.width, (im.size, r["x"])
    out = Image.new("RGB", (W, H))
    out.paste(im.crop((r["x"], 0, r["x"] + W, a)).resize((W, b), Image.BICUBIC), (0, 0))
    out.paste(im.crop((r["x"], a, r["x"] + W, a + H - b)), (0, b))
    return out


def text_layer(lines, y, H):
    lay = Image.new("RGBA", (W, H), NAVY + (0,)); d = ImageDraw.Draw(lay)
    for ln in lines:
        t, size, acc = ln or ("", 84, 0)
        f = q.font("P.ttf", size, 700)
        assert d.textlength(t, font=f) < W - 150, t
        y += round(size * 1.28)
        d.text((W / 2, y), t, font=f, fill=(ACC if acc else NAVY) + (255,), anchor="ms")
    return lay


def frame_layer(H, cta):
    """Незмінне в серії: плашка зверху й заклик знизу (у межах безпечної зони)."""
    lay = Image.new("RGBA", (W, H), (255, 255, 255, 0)); d = ImageDraw.Draw(lay)
    top = 230 if H == 1920 else 70
    f = q.font("M.ttf", 34, 800); t = "ПСИХОЛОГІЯ ЖИТТЯ"; w = d.textlength(t, font=f)
    d.rounded_rectangle((W/2 - w/2 - 34, top, W/2 + w/2 + 34, top + 66), 33, fill=ACC + (255,))
    d.text((W/2, top + 34), t, font=f, fill="white", anchor="mm")
    f1, f2 = q.font("M.ttf", 36, 600), q.font("M.ttf", 42, 800)
    w1, w2 = d.textlength(cta[0], font=f1), d.textlength(cta[1], font=f2)
    extra = 46 if len(cta) > 2 else 0  # другий рядок: що людина отримає
    y = (1400 if H == 1920 else 1210) - extra
    x = (W - w1 - w2) / 2
    d.rounded_rectangle((x - 40, y, x + w1 + w2 + 40, y + 92 + extra), 46, fill=NAVY + (240,))
    if extra:
        d.text((W / 2, y + 108), cta[2], font=q.font("M.ttf", 34, 600), fill="white", anchor="ms")
    d.text((x, y + 60), cta[0], font=f1, fill="white", anchor="ls")
    d.text((x + w1, y + 60), cta[1], font=f2, fill=(255, 200, 120), anchor="ls")
    return lay


def render(r, times, cta):
    H = r.get("h", 1920); bg = background(r, H); fr = frame_layer(H, cta)
    y0 = 320 if H == 1920 else 150
    layers = [(s, e, text_layer(l, y0, H)) for s, e, l in r["scenes"]]
    for t in times:
        k = 1 / (1 + 0.05 * t / r.get("dur", 1))
        im = bg.transform((W, H), Image.AFFINE, (k, 0, W/2*(1-k), 0, k, H*.6*(1-k)), Image.BICUBIC) if t else bg.copy()
        for s, e, lay in layers:
            a = 1.0 if s == 0 else q.ease((t - s) / .5)
            if e is not None: a *= 1 - q.ease((t - e + .35) / .35)
            if a > 0: im.paste(lay, (0, 0), lay.getchannel("A").point(lambda v: round(v * a)))
        im.paste(fr, (0, 0), fr)
        yield im


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    inshi = "--inshi" in sys.argv
    out = Path(args[1]); out.mkdir(parents=True, exist_ok=True)
    for name in ITEMS if args[0] == "all" else [args[0]]:
        r = ITEMS[name]; suf = "-inshi" if inshi else ""
        cta = r.get("cta_alt", CTA_ALT) if inshi else r.get("cta", CTA_IG)
        if "h" in r:
            next(render(r, [0], cta)).save(out / f"{name}{suf}.jpg", quality=93); continue
        if "--stills" in sys.argv:
            for i, im in enumerate(render(r, [0, r["scenes"][-1][0] - .5, r["dur"]], cta)):
                im.save(out / f"{name}-{i}.jpg", quality=88)
            continue
        wav = out / f"{name}.wav"; q.music(r["dur"], wav, r["shift"])
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
            "-i", str(wav), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.0", "-bf", "0", "-g", "30", "-c:a", "aac", "-b:a", "128k", "-ar", "48000",
            "-ac", "2", "-use_editlist", "0", "-movflags", "+faststart", "-shortest", str(out / f"{name}{suf}.mp4")], stdin=subprocess.PIPE)
        for im in render(r, (i / FPS for i in range(int(r["dur"] * FPS))), cta): p.stdin.write(im.tobytes())
        p.stdin.close(); assert p.wait() == 0; wav.unlink()


main()
