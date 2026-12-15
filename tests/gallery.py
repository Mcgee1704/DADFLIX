"""Reproducible Chromium integration test with a fresh profile and synthetic catalog."""
import base64
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile
import time
from urllib.request import build_opener, ProxyHandler, Request

web = build_opener(ProxyHandler({}))
def request(route, arg=None, method=None):
    data = None if arg is None else json.dumps(arg).encode()
    req = Request("http://127.0.0.1:9556"+route, data, method=method,
                  headers={"Content-Type":"application/json"})
    with web.open(req,timeout=35) as res:
        return json.load(res)["value"]


def run(out,profile):
    for _ in range(50):
        try:
            request("/status")
            break
        except OSError:
            time.sleep(.15)
    options = dict(binary=shutil.which("chromium"),args=[
        "--headless","--autoplay-policy=no-user-gesture-required","--disable-extensions","--disable-background-networking","--no-first-run",
        "--disable-sync","--mute-audio","--window-size=1440,1010","--user-data-dir="+profile])
    caps = {"browserName":"chrome","goog:chromeOptions":options}
    sid = request("/session",{"capabilities":{"alwaysMatch":caps}})["sessionId"]
    def cmd(route, args=None, method=None):
        return request("/session/"+sid+"/"+route,args,method)
    def js(code):
        return cmd("execute/sync",{"script":code,"args":[]})
    def wait(expr):
        for _ in range(35):
            if js("return "+expr):
                return
            time.sleep(.15)
        print(js("return document.body.innerText.slice(0,200)"))
        print(js("return [video.error?.message, video.videoWidth,video.currentTime,video.paused]"))
        print(cmd("log",{"type":"browser"})[-3:])
        raise RuntimeError(expr)
    def shot(name):
        (out/(name+".png")).write_bytes(base64.b64decode(cmd("screenshot")))
    try:
        port = int(sys.argv[2]) if len(sys.argv)>2 else 8791
        cmd("url", {"url":f"http://127.0.0.1:{port}/"})
        wait("document.querySelectorAll('.tile').length===7")
        assert js("return items.map(x=>x.id)") == ["light","wind","train","lake","sand","moon","signal"]
        wait("document.querySelector('#cover').naturalWidth>0 && [...document.querySelectorAll('.tile img')].slice(0,4).every(x=>x.complete)")
        shot("arrival")
        js("document.querySelector('#actions button').click()")
        if js("return Boolean(afterIntro)"):
            wait("video.currentTime>0.15 && video.videoWidth===1920")
            js("document.querySelector('#marker').click()")
        wait("video.currentTime>0.5 && video.videoWidth===1280")
        js("video.pause();video.currentTime=7")
        wait("!video.seeking && video.paused")
        js("document.querySelector('#marker').click()")
        wait("document.querySelector('#message').textContent.includes('Highlight') && marks[0]===7")
        shot("player")
        js("document.querySelector('#back').click();document.querySelectorAll('nav button')[1].click()")
        wait("document.querySelectorAll('h2').length===2 && document.querySelector('#cover').src.endsWith('wind.jpg') && document.querySelector('#cover').complete")
        shot("library")
        js("document.querySelectorAll('nav button')[3].click();document.querySelector('#actions button').click()")
        wait("video.videoHeight===1920 && video.currentTime>0")
        print("Chromium: catalog, playback, seek, highlight, seasons, vertical short OK")
    finally:
        request("/session/"+sid,method="DELETE")


if __name__=="__main__":
    output = Path(sys.argv[1]).resolve()
    if output.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Save captures outside the source tree and review them first")
    output.mkdir()
    with tempfile.TemporaryDirectory() as profile:
        proc = sp.Popen(["chromedriver","--port=9556"],stdout=sp.DEVNULL)
        try:
            run(output,profile)
        finally:
            proc.terminate()
            proc.wait()
