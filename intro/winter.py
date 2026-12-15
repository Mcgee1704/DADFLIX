"""Render both seasonal titles from the original DADFLIX glyph and sound masters."""
from pathlib import Path
import math
import os
import subprocess as sp
import tempfile
import wave
import numpy as np

HERE = Path(__file__).resolve().parent
DEST = HERE.parent / "Intro"
ENV = dict(os.environ, OMP_NUM_THREADS="3")
FFMPEG = ["ffmpeg", "-nostdin", "-v", "error", "-filter_threads", "1", "-threads", "2"]


def bells(source, target, kids):
    with wave.open(str(source), "rb") as wav:
        assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) == (2, 2, 48000)
        mix = np.frombuffer(wav.readframes(wav.getnframes()), "<i2").reshape(-1, 2) / 32768.
    # D major for Kids, G major for the final chord of the regular version.
    notes = ([(.888, 880, .035, -.47), (1.39, 1174.66, .036, .18),
              (1.69, 1479.98, .031, .45), (1.98, 1174.66, .022, -.16)] if kids else
             [(2.965, 1174.66, .033, -.43), (3.17, 1567.98, .029, .21),
              (3.61, 987.77, .028, .52), (3.87, 1174.66, .022, -.26)])
    for at, pitch, volume, pan in notes:
        idx = round(at * 48000)
        t = np.arange(len(mix)-idx)/48000
        ring = sum(amp * np.sin(math.tau * pitch * ratio * t) * np.exp(-t/tail)
                   for ratio, amp, tail in [(1, 1, .34), (1.003, .42, .41), (2.18, .24, .132),
                                            (3.03, .15, .108), (4.39, .061, .080)])
        ring *= (1 - np.exp(-t/.003)) * np.minimum(1, (t[-1]-t)/.38)**2
        mix[idx:] += volume * ring[:, None] * np.sqrt([1-pan, 1+pan])
    mix *= min(1., .86/np.max(np.abs(mix)))
    with wave.open(str(target), "wb") as wav:
        wav.setparams((2, 2, 48000, 0, "NONE", "NONE"))
        wav.writeframes((mix * 32767).round().astype("<i2").tobytes())


def render(temp, kids):
    name = "DADFLIX" + ("-Kids" if kids else "") + "-Winter"
    master, hd = [temp / (name + "-" + size + ".mp4") for size in ["4K", "HD"]]
    sound = temp / (name + ".wav")
    bells(HERE / ("kids.wav" if kids else "dadflix.wav"), sound, kids)
    options = ["-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast",
               "-crf", "15", "-g", "25", "-threads", "3", "-colorspace", "bt709",
               "-color_trc", "bt709", "-color_primaries", "bt709", "-movflags", "+faststart",
               "-metadata", "title=" + name.replace("-", " ")]
    with sp.Popen([temp / "intro", str(int(kids)), "3840"], cwd=HERE, env=ENV, stdout=sp.PIPE) as video:
        try:
            sp.run(FFMPEG + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "3840x2160",
                   "-framerate", "25", "-i", "pipe:0", "-i", sound,
                   "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                   *options, "-level:v", "5.1", "-maxrate", "24M", "-bufsize", "28M",
                   "-c:a", "aac", "-b:a", "256k", master], stdin=video.stdout, check=True)
        finally:
            video.stdout.close()
        if video.wait():
            raise RuntimeError("Fehler beim Rendern von " + name)
    sp.run(FFMPEG+["-i", master, "-vf", "scale=1920:1080:flags=lanczos", *options,
            "-level:v", "4.1", "-maxrate", "10M", "-bufsize", "12M", "-c:a", "copy", hd],
           check=True)
    sp.run(FFMPEG+["-ss", "2" if kids else "4", "-i", hd, "-frames:v", "1",
            "-q:v", "2", temp / (name + ".jpg")], check=True)
    print(name, "fertig", flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        folder = Path(folder)
        sp.run(["g++", "-std=c++17", "-fopenmp", "-O3", "-march=native", "-ffast-math",
                "-DDADFLIX_WINTER", "titel.cpp", "-o", folder/"intro"], cwd=HERE, check=True)
        for kids in [False, True]:
            render(folder, kids)
        for path in folder.glob("DADFLIX*"):
            if path.suffix in [".mp4", ".jpg"]:
                path.replace(DEST / path.name)
