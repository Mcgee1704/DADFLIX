#!/usr/bin/env python3
"""DADFLIX portable edition. Originals and edit plans never enter the web root."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import tempfile

ROOT = Path(__file__).resolve().parent
FPS = 25
RESERVE = 1024**3
SLUG = re.compile(r"[a-z0-9][a-z0-9_-]{0,47}")
FF = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-filter_threads", "2"]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def external(path):
    path = Path(path).expanduser().resolve()
    require(not path.is_relative_to(ROOT), "Daten außerhalb des Repositorys ablegen")
    return path


def source(base, name, suffixes):
    path = (base / name).resolve(strict=True)
    require(path.is_relative_to(base) and path.is_file() and path.suffix.lower() in suffixes,
            "Quelle außerhalb des Projektordners oder falscher Dateityp")
    return path


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024**2), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path):
    args = ["ffprobe", "-v", "error", "-protocol_whitelist", "file",
            "-show_streams", "-show_format", "-of", "json", str(path)]
    data = json.loads(sp.check_output(args))
    streams = data["streams"]
    v = next((s for s in streams if s["codec_type"] == "video"), None)
    require(v and not v.get("disposition", {}).get("attached_pic"), "Kein reguläres Video")
    require(v.get("color_transfer") not in ("smpte2084", "arib-std-b67"),
            "HDR vorab kontrolliert nach SDR wandeln")
    rotation = sum(i.get("rotation", 0) for i in v.get("side_data_list", []))
    width, height = v["width"], v["height"]
    if rotation % 180:
        width, height = height, width
    return dict(width=width, height=height, audio=any(s["codec_type"] == "audio" for s in streams),
                duration=float(v.get("duration") or data["format"]["duration"]))


def frame(seconds):
    require(type(seconds) in (float, int) and math.isfinite(seconds)
            and 0 <= seconds <= 86400, "Ungültige Zeit")
    return math.floor(seconds * FPS + .5)


def highlights(cuts, marks):
    """Project edit-timeline marks back onto the original source intervals."""
    require(isinstance(marks, list) and 1 <= len(marks) <= 12, "Bitte 1 bis 12 Marken setzen")
    length = sum(b-a for _, a, b in cuts)
    windows = []
    for p in sorted(set(map(frame, marks))):
        require(p < length, "Marke hinter dem Ende")
        start, end = max(0, p-3*FPS), min(length, p+5*FPS)
        if windows and start <= windows[-1][1]:
            windows[-1][1] = max(windows[-1][1], end)
        else:
            windows.append([start, end])
    result = []
    for start, end in windows:
        t = 0
        for path, a, b in cuts:
            left, right = max(t, start), min(t+b-a, end)
            if right > left:
                result.append((path, a+left-t, a+right-t))
            t += b-a
    return result


def plan_rows(manifest):
    book = json.loads(manifest.read_text(encoding="utf-8"))
    require(book.get("version") == 1, "Unbekanntes Format")
    known, originals = set(), {}
    for item in book["titles"]:
        if item.get("audience") != "family":
            continue
        key = item["id"]
        require(SLUG.fullmatch(key) and key not in known, "ID ungültig oder doppelt")
        known.add(key)
        kind = item["kind"]
        require(kind in ("Film", "Folge", "Short"), "Unbekannte Gattung")
        if kind == "Short":
            require(item.get("from") in originals, "Freigegebene Originalzeitachse fehlt")
            cuts = highlights(originals[item["from"]], item["marks"])
        else:
            cuts = []
            for name, begin, end in item["cuts"]:
                p = source(manifest.parent, name, {".mp4", ".mov", ".mkv", ".m4v"})
                a, b = frame(begin), frame(end)
                require(a < b, "Leerer Schnitt")
                cuts.append((p, a, b))
            originals[key] = cuts
        require(0 < len(cuts) <= 64, "1 bis 64 Einstellungen pro Titel")
        if kind == "Folge":
            require(item.get("series") and type(item.get("season")) is int
                    and item["season"] > 0, "Serie oder Staffel fehlt")
        for field in ("title", "series", "description"):
            text = item.get(field, "")
            require(isinstance(text, str) and len(text) <= 450, "Text zu lang")
        require(item["title"].strip(), "Titel fehlt")
        yield item, cuts


def render(folder, project, item, cuts, meta):
    key = item["id"]
    vertical = item["kind"] == "Short"
    total = sum(b-a for _, a, b in cuts)
    uhd = sum(b-a for p, a, b in cuts if meta[p]["width"] >= 3800)
    width = 3840 if uhd * 2 > total else 1920
    w, h = (1080, 1920) if vertical else (width, width * 9 // 16)
    if not vertical and max(meta[p]["width"] for p, _, _ in cuts) < 1920:
        w = max(32, max(meta[p]["width"] for p, _, _ in cuts)//32*32)
        h = w * 9 // 16
    peak = 40 if w >= 3800 else 12
    require(shutil.disk_usage(folder).free > RESERVE + (total/FPS+5)*(peak+1)*150000,
            "Weniger als 1 GiB Reserve nach geschätztem Export")
    args = [*FF, "-filter_complex_threads", "2"]
    graphs = []
    for i, (path, a, b) in enumerate(cuts):
        m = meta[path]
        require(b <= round(m["duration"]*FPS), "Schnitt reicht über die Quelle hinaus")
        seconds = (b-a)/FPS
        args += ["-ss", str(a/FPS), "-t", str(seconds), "-threads", "2",
                 "-protocol_whitelist", "file", "-i", str(path)]
        if vertical:
            x = item.get("focus", 0.5)
            require(type(x) in (float, int) and 0 <= x <= 1, "Fokus außerhalb des Bildes")
            fit = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:(iw-ow)*{x}:(ih-oh)/2"
        else:
            fit = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2"
        graphs.append(f"[{i}:v:0]setpts=PTS-STARTPTS,fps={FPS},{fit},setsar=1,format=yuv420p,"
                      f"tpad=stop_mode=clone:stop_duration=0.08,trim=end_frame={b-a},setpts=N/{FPS}/TB[v{i}]")
        audio = f"[{i}:a:0]aresample=48000" if m["audio"] else "anullsrc=r=48000:cl=stereo"
        graphs.append(audio + f",aformat=sample_fmts=fltp:channel_layouts=stereo,apad,"
                      f"atrim=end_sample={(b-a)*1920},asetpts=N/SR/TB[a{i}]")
    # Concat each stream separately. Do not let a padded audio packet duplicate a picture.
    n = len(cuts)
    graphs.append("".join(f"[v{i}]" for i in range(n)) +
                  f"concat=n={n}:v=1:a=0,settb=1/25,setpts=N[cut]")
    graphs.append("".join(f"[a{i}]" for i in range(n)) +
                  f"concat=n={n}:v=0:a=1,asettb=1/48000,asetpts=N[audio]")
    effects = []
    target = folder / (key+".mp4")
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        for option, name, effect in (("lut", "look.cube", "lut3d=look.cube"),
                                     ("captions", "text.srt", "subtitles=text.srt")):
            if option in item:
                shutil.copyfile(source(project, item[option], {Path(name).suffix}), Path(temp)/name)
                effects.append(effect)
        graphs.append("[cut]"+(",".join(effects) or "null")+"[out]")
        graphs.append("[audio]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[mix]")
        sp.run([*args, "-filter_complex", ";".join(graphs), "-map", "[out]", "-map", "[mix]",
                "-t", str(total/FPS), "-map_metadata", "-1", "-map_chapters", "-1", "-c:v", "libx264", "-threads", "4",
                "-preset", "veryfast", "-crf", "18", "-maxrate", f"{peak}M", "-bufsize", f"{2*peak}M",
                "-g", "25", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", str(target)], cwd=temp, check=True)
    m = probe(target)
    require((m["width"], m["height"]) == (w, h) and m["audio"]
            and abs(m["duration"]-total/FPS) <= .021, "Exportdauer oder Spuren weichen ab")
    sp.run([*FF, "-ss", str(m["duration"]*.33), "-i", str(target), "-frames:v", "1",
            "-vf", "scale=1440:-2", "-q:v", "2", str(folder/(key+".jpg"))], check=True)
    poster = folder/(key+".jpg")
    # Only these fields may leave the workstation.
    row = {k: item[k] for k in ("id", "title", "kind", "description", "year", "series", "season")
           if k in item}
    return dict(row, **m, size=target.stat().st_size, sha256=digest(target), poster=digest(poster))


def add_intros(folder, where, kids):
    root = external(where)
    for winter in (False, True):
        title = "DADFLIX" + ("-Kids" if kids else "") + ("-Winter" if winter else "")
        path = source(root, title+"-HD.mp4", {".mp4"})
        key = title.lower()
        info = probe(path)
        require(info["duration"] < 10 and path.stat().st_size < 24*1024**2, "Intro zu groß")
        movie = folder/(key+".mp4")
        shutil.copyfile(path, movie)
        poster = folder/(key+".jpg")
        sp.run([*FF, "-ss", str(info["duration"]*.7), "-i", str(movie),
                "-frames:v", "1", "-q:v", "2", str(poster)], check=True)
        yield dict(id=key, title=title, kind="Intro", winter=winter, kids=kids, **info,
                   size=movie.stat().st_size, sha256=digest(movie), poster=digest(poster))


def build(manifest, dest, intros=None, kids=False):
    manifest, dest = external(manifest), external(dest)
    require(not dest.exists(), "Neues Ziel angeben. Vorhandene Bibliotheken bleiben erhalten")
    dest.parent.mkdir(parents=True, exist_ok=True)
    rows = list(plan_rows(manifest))
    require(rows, "Keine ausdrücklich freigegebenen Titel")
    meta = {p: probe(p) for p in {p for _, cuts in rows for p, _, _ in cuts}}
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        folder = Path(temp)/"DADFLIX"
        folder.mkdir()
        catalog = []
        for item, cuts in rows:
            print("Render", item["id"], flush=True)
            catalog.append(render(folder, manifest.parent, item, cuts, meta))
        if intros:
            require(not any(row["id"].startswith("dadflix") for row in catalog), "Reservierte Intro-ID")
            catalog.extend(add_intros(folder, intros, kids))
        payload = json.dumps(dict(version=1, titles=catalog), ensure_ascii=False, indent=2)
        (folder/"catalog.json").write_text(payload, encoding="utf-8")
        verify(folder)
        folder.rename(dest)


def verify(folder):
    folder = external(folder)
    catalog = json.loads((folder/"catalog.json").read_text())
    require(catalog["version"] == 1 and catalog["titles"], "Ungültiger Katalog")
    for row in catalog["titles"]:
        require(SLUG.fullmatch(row["id"]), "Unzulässige ID")
        for ext, key in ((".mp4", "sha256"), (".jpg", "poster")):
            file = folder/(row["id"]+ext)
            require(not file.is_symlink() and digest(file)==row[key], "Prüfsumme abweichend")
            if ext == ".mp4":
                require(file.stat().st_size == row["size"], "Dateigröße abweichend")
                sp.run([*FF, "-protocol_whitelist", "file", "-i", str(file),
                        "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"], check=True)
    print("Vollständig dekodiert:", len(catalog["titles"]), flush=True)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    for name in ("demo", "verify", "serve", "build"):
        cmd = commands.add_parser(name)
        if name == "build":
            cmd.add_argument("plan", type=Path)
        if name in ("build", "demo"):
            cmd.add_argument("--intros", type=Path, help="Ordner mit den HD-Fassungen")
            cmd.add_argument("--kids", action="store_true", help="Kids-Intro, keine Altersprüfung")
        if name == "serve":
            cmd.add_argument("--port", type=int, default=8791)
            cmd.add_argument("--share", action="append", default=[], metavar="ID")
        cmd.add_argument("path", type=Path)
    args = parser.parse_args()
    base = external(args.path)
    if args.cmd == "demo":
        from demo import generate
        require(not base.exists(), "Neuen Ordner angeben")
        base.mkdir(parents=True)
        generate(base)
        build(base/"cuts.json", base/"DADFLIX",args.intros,args.kids)
    elif args.cmd == "build":
        build(args.plan, base,args.intros,args.kids)
    elif args.cmd == "verify":
        verify(base)
    else:
        from server import serve
        serve(base, args.port, args.share)


if __name__ == "__main__":
    main()
