#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Record the stories and rhymes with the Kokoro A.I. voices (Apache 2.0).
Only needed after changing a story. Needs sherpa-onnx, ffmpeg, and the folder
from kokoro-en-v0_19.tar.bz2 (sherpa-onnx releases, tts-models). Give it the
names of narrators to record only those:

  nix-shell -p ffmpeg 'python3.withPackages (p: [ p.sherpa-onnx ])' \\
    --run 'python3 tools/record_stories.py FOLDER CACHE [sarah ...]'
"""
import array
import hashlib
import os
import re
import subprocess
import sys
import wave

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
os.environ["SONA_EDUCATION_SILENT"] = "1"

from sona_kids_education.content import RHYMES, STORIES  # noqa: E402
from sona_kids_education.recording import path_of  # noqa: E402

MODEL, CACHE = sys.argv[1:3]
ONLY = sys.argv[3:]
# (Kokoro speaker, speed, change of pitch)
NARRATORS = {"sarah": (3, 0.9, 1), "michael": (6, 0.9, 1),
             "emma": (7, 0.9, 1), "george": (9, 0.9, 1)}
ROLES = {"c": (1, 0.95, 1.2), "t": (4, 0.95, 1.4), "w": (5, 0.85, 0.82),
         "m": (10, 0.9, 1), "f": (8, 0.9, 1), "g": (2, 0.95, 0.95),
         "o": (9, 0.8, 0.9)}


def load_engine():
    import sherpa_onnx
    return sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
                model=MODEL + "/model.onnx", voices=MODEL + "/voices.bin",
                tokens=MODEL + "/tokens.txt",
                data_dir=MODEL + "/espeak-ng-data"),
            num_threads=6)))


def run(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL)


def speak(voice, text):
    """A sound file of one voice saying one thing."""
    sid, speed, pitch = voice
    name = hashlib.sha1(repr((voice, text)).encode()).hexdigest()[:20]
    out = os.path.join(CACHE, name + ".wav")
    if not os.path.exists(out):
        raw = out + ".raw.wav"
        sound = engine.generate(text, sid=sid, speed=speed)
        with wave.open(raw, "wb") as fh:
            fh.setnchannels(1)
            fh.setsampwidth(2)
            fh.setframerate(sound.sample_rate)
            fh.writeframes(array.array("h", (
                int(max(-1, min(1, x)) * 32767)
                for x in sound.samples)).tobytes())
        run("ffmpeg", "-y", "-i", raw, "-af",
            "asetrate=24000*%g,aresample=24000,atempo=%g,apad=pad_dur=0.25"
            % (pitch, 1 / pitch), "-ac", "1", out + ".part.wav")
        os.remove(raw)
        os.replace(out + ".part.wav", out)
    return out


def pieces(book, page, narrator):
    told = list(book.parts[page])
    if page == 0:
        told.insert(0, ("n", book.title + "."))
    for who, words in told:
        # Each line of a rhyme is one breath.
        for line in words.split("\n"):
            if re.search(r"\w", line):
                line = line.replace("ussycat", "ussy cat")  # or it is misread
                yield (NARRATORS[narrator] if who == "n" else ROLES[who]), line


def record(book, page, narrator):
    out = path_of(narrator, book.title, page)
    if os.path.exists(out):
        return
    os.makedirs(os.path.dirname(out), exist_ok=True)
    files = [speak(v, t) for v, t in pieces(book, page, narrator)]
    args = ["ffmpeg", "-y"]
    for f in files:
        args += ["-i", f]
    run(*args, "-filter_complex", "%sconcat=n=%d:v=0:a=1,"
        "loudnorm=I=-18:TP=-2,aresample=24000[o]" % (
            "".join("[%d:a]" % i for i in range(len(files))), len(files)),
        "-map", "[o]", "-c:a", "libopus", "-b:a", "28k", "-ac", "1",
        "-fflags", "+bitexact", out + ".part.ogg")
    os.replace(out + ".part.ogg", out)


os.makedirs(CACHE, exist_ok=True)
jobs = [(b, p, n) for n in ONLY or NARRATORS for b in STORIES + RHYMES
        for p in range(len(b.pages))]
engine = load_engine()
clips = list(dict.fromkeys(c for j in jobs for c in pieces(*j)))
for i, clip in enumerate(clips, 1):
    speak(*clip)
    if i % 25 == 0:
        print("%d of %d clips" % (i, len(clips)), flush=True)
for job in jobs:
    record(*job)
print("%d pages recorded" % len(jobs))
