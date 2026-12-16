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
    require(not path.is_relative_to(ROOT), "Keep media outside the repository")
    return path


def source(base, name, suffixes):
    path = (base / name).resolve(strict=True)
    require(path.is_relative_to(base) and path.is_file() and path.suffix.lower() in suffixes,
            "Source outside the project or unsupported file type")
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
    require(v and not v.get("disposition", {}).get("attached_pic"), "Expected a video stream")
    require(v.get("color_transfer") not in ("smpte2084", "arib-std-b67"),
            "Convert HDR to SDR before rendering")
    rotation = sum(i.get("rotation", 0) for i in v.get("side_data_list", []))
    width, height = v["width"], v["height"]
    if rotation % 180:
        width, height = height, width
    return dict(width=width, height=height, audio=any(s["codec_type"] == "audio" for s in streams),
                duration=float(v.get("duration") or data["format"]["duration"]))


def frame(seconds):
    require(type(seconds) in (float, int) and math.isfinite(seconds)
            and 0 <= seconds <= 86400, "Invalid timestamp")
    return math.floor(seconds * FPS + .5)


def highlights(cuts, marks):
    """Project edit-timeline marks back onto the original source intervals."""
    require(isinstance(marks, list) and 1 <= len(marks) <= 12, "Choose between 1 and 12 highlights")
    length = sum(b-a for _, a, b in cuts)
    windows = []
    for p in sorted(set(map(frame, marks))):
        require(p < length, "Highlight outside the timeline")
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
    require(book.get("version") == 1, "Unsupported plan format")
    known, originals, local_only = set(), {}, set()
    for item in book["titles"]:
        if item.get("audience") != "family":
            continue
        key = item["id"]
        require(SLUG.fullmatch(key) and key not in known, "Invalid or duplicate ID")
        known.add(key)
        # Preserve edit plans created with the first release.
        if item["kind"] == "Folge":
            item = dict(item, kind="Episode")
        kind = item["kind"]
        require(kind in ("Film", "Episode", "Short"), "Unknown title type")
        require(type(item.get("localOnly", False)) is bool, "Invalid localOnly setting")
        if item.get("localOnly"):
            local_only.add(key)
        if kind == "Short":
            require(item.get("from") in originals, "Missing approved source timeline")
            if item["from"] in local_only:
                item = dict(item, localOnly=True)
            cuts = highlights(originals[item["from"]], item["marks"])
        else:
            cuts = []
            for name, begin, end in item["cuts"]:
                p = source(manifest.parent, name, {".mp4", ".mov", ".mkv", ".m4v"})
                a, b = frame(begin), frame(end)
                require(a < b, "Empty cut")
                cuts.append((p, a, b))
            originals[key] = cuts
        require(0 < len(cuts) <= 64, "Use 1 to 64 shots per title")
        if kind == "Episode":
            require(item.get("series") and type(item.get("season")) is int
                    and item["season"] > 0, "Missing series or season")
        for field in ("title", "series", "description"):
            text = item.get(field, "")
            require(isinstance(text, str) and len(text) <= 450, "Text too long")
        require(item["title"].strip(), "Missing title")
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
            "Estimated free space after export is below 1 GiB")
    args = [*FF, "-filter_complex_threads", "2"]
    graphs = []
    for i, (path, a, b) in enumerate(cuts):
        m = meta[path]
        require(b <= round(m["duration"]*FPS), "Cut extends beyond source duration")
        seconds = (b-a)/FPS
        args += ["-ss", str(a/FPS), "-t", str(seconds), "-threads", "2",
                 "-protocol_whitelist", "file", "-i", str(path)]
        if vertical:
            x = item.get("focus", 0.5)
            require(type(x) in (float, int) and 0 <= x <= 1, "Focus outside the frame")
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
            and abs(m["duration"]-total/FPS) <= .021, "Unexpected duration or streams in export")
    sp.run([*FF, "-ss", str(m["duration"]*.33), "-i", str(target), "-frames:v", "1",
            "-vf", "scale=1440:-2", "-q:v", "2", str(folder/(key+".jpg"))], check=True)
    poster = folder/(key+".jpg")
    # Only these fields may leave the workstation.
    row = {k: item[k] for k in ("id", "title", "kind", "description", "year", "series", "season", "localOnly")
           if k in item}
    return dict(row, **m, size=target.stat().st_size, sha256=digest(target), poster=digest(poster))


def add_intros(folder, where, kids):
    root = external(where)
    for winter in (False, True):
        title = "DADFLIX" + ("-Kids" if kids else "") + ("-Winter" if winter else "")
        path = source(root, title+"-HD.mp4", {".mp4"})
        key = title.lower()
        info = probe(path)
        require(info["duration"] < 10 and path.stat().st_size < 24*1024**2, "Intro exceeds size or duration limit")
        movie = folder/(key+".mp4")
        shutil.copyfile(path, movie)
        poster = folder/(key+".jpg")
        sp.run([*FF, "-ss", str(info["duration"]*.7), "-i", str(movie),
                "-frames:v", "1", "-q:v", "2", str(poster)], check=True)
        yield dict(id=key, title=title, kind="Intro", winter=winter, kids=kids, **info,
                   size=movie.stat().st_size, sha256=digest(movie), poster=digest(poster))


def build(manifest, dest, intros=None, kids=False):
    manifest, dest = external(manifest), external(dest)
    require(not dest.exists(), "Choose a new destination to keep existing libraries intact")
    dest.parent.mkdir(parents=True, exist_ok=True)
    rows = list(plan_rows(manifest))
    require(rows, "No explicitly approved titles")
    meta = {p: probe(p) for p in {p for _, cuts in rows for p, _, _ in cuts}}
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        folder = Path(temp)/"DADFLIX"
        folder.mkdir()
        catalog = []
        for item, cuts in rows:
            print("Render", item["id"], flush=True)
            catalog.append(render(folder, manifest.parent, item, cuts, meta))
        if intros:
            require(not any(row["id"].startswith("dadflix") for row in catalog), "Reserved intro ID")
            catalog.extend(add_intros(folder, intros, kids))
        payload = json.dumps(dict(version=1, titles=catalog), ensure_ascii=False, indent=2)
        (folder/"catalog.json").write_text(payload, encoding="utf-8")
        verify(folder)
        folder.rename(dest)


def verify(folder):
    folder = external(folder)
    catalog = json.loads((folder/"catalog.json").read_text())
    require(catalog["version"] == 1 and catalog["titles"], "Invalid catalog")
    for row in catalog["titles"]:
        require(SLUG.fullmatch(row["id"]), "Invalid ID")
        for ext, key in ((".mp4", "sha256"), (".jpg", "poster")):
            file = folder/(row["id"]+ext)
            require(not file.is_symlink() and digest(file)==row[key], "Checksum mismatch")
            if ext == ".mp4":
                require(file.stat().st_size == row["size"], "File size mismatch")
                sp.run([*FF, "-protocol_whitelist", "file", "-i", str(file),
                        "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"], check=True)
    print("Fully decoded:", len(catalog["titles"]), flush=True)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    for name in ("demo", "verify", "serve", "build"):
        cmd = commands.add_parser(name)
        if name == "build":
            cmd.add_argument("plan", type=Path)
        if name in ("build", "demo"):
            cmd.add_argument("--intros", type=Path, help="Directory containing the HD intros")
            cmd.add_argument("--kids", action="store_true", help="Use the Kids intro. This does not enforce age restrictions")
        if name == "serve":
            cmd.add_argument("--port", type=int, default=8791)
            cmd.add_argument("--share", action="append", default=[], metavar="ID")
        cmd.add_argument("path", type=Path)
    args = parser.parse_args()
    base = external(args.path)
    if args.cmd == "demo":
        from demo import generate
        require(not base.exists(), "Choose a new directory")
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
