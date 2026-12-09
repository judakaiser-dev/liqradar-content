#!/usr/bin/env python3
"""Schnitt-Agent: rendert ein 9:16-Short aus Szenen-JSON + Voiceover.

Aufruf: python3 render.py scenes.json voice.mp3 out.mp4
Szenen werden an den Sprechpausen der Stimme ausgerichtet (ffmpeg silencedetect).
"""
import json, math, re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
ROOT = Path(__file__).resolve().parent
NAVY, CYAN, RED, GREEN, GOLD, WHITE = (11, 18, 32), (56, 189, 248), (248, 113, 113), (74, 222, 128), (234, 179, 8), (255, 255, 255)
F = str(Path(__file__).resolve().parent / "assets/fonts/Inter-{}.otf")  # Schriften liegen im Repo
MONO = str(Path(__file__).resolve().parent / "assets/fonts/JetBrainsMono-ExtraBold.ttf")
_fonts = {}


def font(w, s):
    k = (w, s)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(MONO if w == "mono" else F.format(w), s)
    return _fonts[k]


def ease_out_back(t):
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


# ---------- Timing aus Sprechpausen ----------
def audio_duration(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())


def speech_segments(p, scenes):
    """Szenengrenzen = die Sprechpause, die der nach Textlänge erwarteten Grenze am nächsten liegt."""
    out = subprocess.run(["ffmpeg", "-i", p, "-af", "silencedetect=noise=-35dB:d=0.12", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    dur = audio_duration(p)
    # Sprechzeit = Gesamtdauer ohne führende/abschließende Stille
    lead = ends[0] if starts and starts[0] < 0.05 else 0.0
    tail = starts[-1] if starts and len(starts) > len(ends) or (ends and ends[-1] > dur - 0.05) else dur
    mids = [(s + e) / 2 for s, e in zip(starts, ends) if lead + 0.2 < s < tail - 0.2]
    expected = [lead + (tail - lead) * b for b in _cum_share(scenes)]
    cuts, last = [0.0], 0.0
    for ex in expected:
        cand = [m for m in mids if m > last + 0.4]
        m = min(cand, key=lambda m: abs(m - ex)) if cand and min(abs(m - ex) for m in cand) < 1.5 else ex
        cuts.append(m); last = m
    cuts.append(dur)
    return list(zip(cuts[:-1], cuts[1:])), dur


def _cum_share(scenes):
    w = [len(s.get("tts", s["say"])) + 8 for s in scenes]  # +8 ≈ Satzpause
    tot, acc, out = sum(w), 0, []
    for x in w[:-1]:
        acc += x; out.append(acc / tot)
    return out


def proportional(scenes, dur):
    tot = sum(len(s["say"]) for s in scenes)
    t, out = 0.0, []
    for s in scenes:
        d = dur * len(s["say"]) / tot
        out.append((t, t + d)); t += d
    return out


# ---------- Bausteine ----------
def background(t):
    bg = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(bg)
    for y in range(H):  # leichter Verlauf
        if y % 4 == 0:
            c = int(10 * y / H)
            d.line([(0, y), (W, y + 3)], fill=(11 + c, 18 + c, 40 + 2 * c), width=4)
    for x in range(0, W, 90):
        d.line([(x, 0), (x, H)], fill=(22, 34, 56), width=1)
    for y in range(0, H, 90):
        d.line([(0, y), (W, y)], fill=(22, 34, 56), width=1)
    cx, cy = W // 2, 1150  # Radar hinter der Figur
    for r in (250, 400, 550):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(26, 60, 90), width=3)
    a = t * 1.6
    d.line([(cx, cy), (cx + 550 * math.cos(a), cy + 550 * math.sin(a))], fill=(40, 110, 150), width=4)
    return bg


def text_box(img, txt, y, size, color=WHITE, weight="Black", bg=None, scale=1.0, rot=0, alpha=255):
    f = font(weight, max(8, int(size * scale)))
    lines = txt.split("\n")
    dummy = ImageDraw.Draw(img)
    ws = [dummy.textbbox((0, 0), l, font=f, stroke_width=6) for l in lines]
    lw = max(b[2] - b[0] for b in ws); lh = int(f.size * 1.15)
    pad = int(28 * scale)
    if lw + 2 * pad > W - 80 and scale > 0.3:  # QM: nie ueber den Bildrand
        return text_box(img, txt, y, size, color, weight, bg, scale * (W - 80) / (lw + 2 * pad) * 0.97, rot, alpha)
    layer = Image.new("RGBA", (lw + 2 * pad, lh * len(lines) + 2 * pad), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    if bg:
        ld.rounded_rectangle([0, 0, layer.width - 1, layer.height - 1], radius=int(26 * scale), fill=bg + (235,))
    for i, l in enumerate(lines):
        b = ld.textbbox((0, 0), l, font=f, stroke_width=6)
        x = (layer.width - (b[2] - b[0])) // 2 - b[0]
        ld.text((x, pad + i * lh - b[1] // 2), l, font=f, fill=color, stroke_width=6 if not bg else 0, stroke_fill=(0, 0, 0))
    if rot:
        layer = layer.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 255:
        layer.putalpha(layer.getchannel("A").point(lambda v: v * alpha // 255))
    img.alpha_composite(layer, ((W - layer.width) // 2, int(y - layer.height / 2)))


_pose_cache = {}


def pose_img(name):
    if name not in _pose_cache:
        im = Image.open(ROOT / "poses" / f"{name}.png").convert("RGBA")
        im = im.crop(im.getbbox())
        s = 1250 / im.height
        _pose_cache[name] = im.resize((int(im.width * s), 1250), Image.LANCZOS)
    return _pose_cache[name]


def shadow(im):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(im.getchannel("A").point(lambda v: v * 110 // 255))
    return sh.filter(ImageFilter.GaussianBlur(18))


def subtitle_chunks(text, n_words=4, max_chars=22):
    out, cur = [], []
    for w in text.split():
        if cur and (len(cur) >= n_words or len(" ".join(cur + [w])) > max_chars):
            out.append(" ".join(cur)); cur = []
        cur.append(w)
    if cur: out.append(" ".join(cur))
    return out


# ---------- Rendern ----------
def render(scenes_path, voice, out):
    spec = json.load(open(scenes_path))
    scenes = spec["scenes"]
    segs, dur = speech_segments(voice, scenes)
    for s, (a, b) in zip(scenes, segs):
        s["t0"], s["t1"] = a, b
    json.dump([{"say": s["say"], "t0": round(s["t0"], 2), "t1": round(s["t1"], 2)} for s in scenes],
              open(Path(out).with_suffix(".timing.json"), "w"), ensure_ascii=False, indent=1)

    extra = {}
    for s in scenes:
        if s.get("image"):
            im = Image.open(ROOT / s["image"]).convert("RGBA")
            if s.get("crop"):
                x0, y0, x1, y1 = s["crop"]; im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
            sc = 1000 / im.width
            im = im.resize((1000, int(im.height * sc)), Image.LANCZOS)
            m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=36, fill=255)
            im.putalpha(m); extra[s["image"]] = im

    total = int(dur * FPS) + int(0.4 * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-i", voice, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5,apad=pad_dur=0.6", "-shortest", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    for fi in range(total):
        t = fi / FPS
        sc = next((s for s in scenes if s["t0"] <= t < s["t1"]), scenes[-1])
        lt = t - sc["t0"]; sd = max(0.01, sc["t1"] - sc["t0"])
        frame = background(t).convert("RGBA")

        # Figur: Einfliegen mit Überschwinger, dann langsamer Zoom, Wackeln bei "shake"
        p = pose_img(sc["pose"])
        k = ease_out_back(min(1, lt / 0.28))
        s = (0.82 + 0.18 * k) * (1 + 0.04 * lt / sd)
        pw, ph = int(p.width * s), int(p.height * s)
        pi = p.resize((pw, ph), Image.BILINEAR)
        dx = int(18 * math.sin(lt * 60)) if sc.get("shake") and lt < 0.5 else 0
        side = sc.get("side", 0)  # -1 links, 1 rechts
        x = (W - pw) // 2 + side * 210 + dx
        y = H - ph - 120 + sc.get("pose_y", 0)
        frame.alpha_composite(shadow(pi), (x + 14, y + 22))
        frame.alpha_composite(pi, (x, y))

        # Bild-Einblendung (z. B. liqradar-Screenshot)
        if sc.get("image"):
            im = extra[sc["image"]]
            k2 = ease_out_back(min(1, lt / 0.3))
            iw = max(10, int(im.width * (0.7 + 0.3 * k2)))
            ii = im.resize((iw, int(im.height * iw / im.width)), Image.BILINEAR)
            frame.alpha_composite(ii, ((W - iw) // 2, 220))

        # Große Zahl / Stempel
        for ov in sc.get("overlays", []):
            delay = ov.get("at", 0) * sd
            if lt < delay:
                continue
            k3 = ease_out_back(min(1, (lt - delay) / 0.22))
            col = {"red": RED, "green": GREEN, "cyan": CYAN, "gold": GOLD, "white": WHITE}[ov.get("color", "white")]
            bgc = {"red": (120, 20, 30), "navy": (15, 30, 55), "cyan": (8, 60, 90)}.get(ov.get("bg")) if ov.get("bg") else None
            text_box(frame, ov["text"], ov.get("y", 420), ov.get("size", 120), col, ov.get("weight", "Black"), bgc,
                     scale=max(0.05, k3), rot=ov.get("rot", 0))

        # Untertitel (Wortgruppen gleichmäßig über die Szene)
        ch = subtitle_chunks(sc["say"])
        ci = min(len(ch) - 1, int(lt / sd * len(ch)))
        text_box(frame, ch[ci].upper(), 1720, 64, WHITE, "ExtraBold", (0, 0, 0))

        # Feste Elemente
        text_box(frame, "KI-generiert", 70, 30, (170, 180, 200), "SemiBold")
        text_box(frame, "LIQRADAR", 130, 44, CYAN, "mono")

        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    print("fertig:", out, f"{dur:.1f}s")


if __name__ == "__main__":
    render(*sys.argv[1:4])
