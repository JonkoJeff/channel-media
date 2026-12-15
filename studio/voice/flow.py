"""Natural narration flow, shared by Brain After Dark (assetedit/longform.py) and Belief Through Time (religion/build.py).
RUNBOOK "VOICE FLOW": 1-2 sentences per Kokoro take (<170 chars, never across a question), speed with +-3% repeatable
variation per take, pause scaled by take length / question and jittered, silence trimmed, 12 ms fades."""
import re
import numpy as np


def takes(text):
    out = []
    for s in re.split(r"(?<=[.!?])\s+", text.strip()):
        if not s: continue
        if out and len(out[-1]) + len(s) < 170 and not out[-1].endswith("?"): out[-1] += " " + s
        else: out.append(s)
    return out


HEAVY = re.compile(r"\b(fear|afraid|terrif\w*|panic|grief|griev\w*|loss|lost|alone|lonely|death|died|dead|tears?|cry|crying|heartbreak\w*|devastat\w*|suffer\w*|trauma\w*|shame|guilt|betray\w*|abandon\w*|dark|silence|never)\b", re.I)
LIGHT = re.compile(r"\b(joy|joyful|happy|laugh\w*|love|loved|hope|delight\w*|wonder\w*|surpris\w*|amazing|incredible|beautiful|warm|free|alive|win|won)\b", re.I)


def expr(sent):
    """Expressive delivery (owner 15 Dec 2026: more emotion in the voice). Returns (speed multiplier, pitch ratio, gain dB, extra lead-in pause s).
    Questions lift, exclamations push, short punch lines slow down with a beat before them, heavy words (fear, loss, death) sink and slow, light words (joy, love, wonder) brighten."""
    s = sent.strip(); sp, r, g, lead = 1.0, 1.0, 0.0, 0.0
    if s.endswith("?"): sp, r = sp * 1.03, r * 1.03
    if s.endswith("!"): sp, r, g = sp * 1.05, r * 1.04, g + 1.5
    if len(s) < 45 and not s.endswith("?"): sp, r, g, lead = sp * 0.93, r * 0.99, g + 1.0, 0.25
    if "..." in s or "\u2026" in s: sp *= 0.92
    h, l = len(HEAVY.findall(s)), len(LIGHT.findall(s))
    if h > l: sp, r, g = sp * 0.94, r * 0.985, g + 0.8
    elif l > h: sp, r = sp * 1.02, r * 1.02
    return sp, r, min(g, 2.0), lead


def shape(k, a, r, g):
    """Pitch shift by resampling (duration was compensated by the speed passed to Kokoro) + gain."""
    if abs(r - 1) > 0.002: a = np.interp(np.arange(0, len(a) - 1, r), np.arange(len(a)), a).astype(np.float32)
    return (a * 10 ** (g / 20)).astype(np.float32)


def say(k, text, voice, speed, seed, pause=0.6, takes_out=None):
    """k = kokoro_tts module; seed makes the variation repeatable (same text -> same audio)."""
    out, t = [], 0.0   # t = running time; takes_out (optional list) receives (start, end, text) of every spoken take = exact caption timing
    for ci, sent in enumerate(takes(text)):
        rng = np.random.default_rng(seed + ci)
        sp, r, g, lead = expr(sent)
        a = shape(k, k.speak(sent[:420], voice, speed * sp / r * float(rng.uniform(0.97, 1.03))), r, g)
        if lead: out.append(np.zeros(int(lead * k.SR), np.float32)); t += lead
        nz = np.nonzero(np.abs(a) > 0.01)[0]
        if len(nz): a = a[max(0, nz[0] - 400):nz[-1] + 900].copy()
        f = int(0.012 * k.SR)
        if len(a) > 2 * f: a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
        ps = pause * (1.25 if sent.rstrip().endswith("?") else 1.0) * (1.15 if len(sent) > 110 else 0.9) * float(rng.uniform(0.85, 1.2))
        if takes_out is not None: takes_out.append((t, t + len(a) / k.SR, sent))
        t += len(a) / k.SR + int(ps * k.SR) / k.SR
        out += [a.astype(np.float32), np.zeros(int(ps * k.SR), np.float32)]
    return np.concatenate(out) if out else np.zeros(2400, np.float32)


WARM = "equalizer=f=160:t=q:w=0.9:g=3.5,equalizer=f=320:t=q:w=1:g=1.5,equalizer=f=3800:t=q:w=1:g=-2.5,lowpass=f=7800"


def warm(path, pitch=1.0):
    """Warmer voice (owner 15 Oct, Brain After Dark): body +3.5 dB around 160 Hz, a little less 3-4 kHz edge, soft top. No timing change."""
    import os, subprocess
    tmp = path + ".w.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-af", (f"asetrate={int(24000 * pitch)},aresample=24000,atempo={1 / pitch:.4f}," if pitch != 1.0 else "") + WARM + ",alimiter=limit=0.89", tmp], check=True)
    os.replace(tmp, path)
