"""Six original moving postcards. No camera footage or remote assets are used."""
from PIL import Image, ImageDraw
from math import sin, cos, pi
import json
import random
import subprocess as sp

W, H = 1280, 720
SCENES = [
    ("light", "The Last Light", "On a tiny island, a lighthouse keeper waits for the last boat before dark.",
     ("#202449", "#df5861", "#ffba62", "#ffd9a1", "#ad4756", "#602c49", "#231d39", "#100f26")),
    ("wind", "Updraft", "Three balloons drift over the first mountain pass.",
     ("#095a80", "#3bbdc5", "#ffdfad", "#fff4ce", "#49889e", "#206477", "#113e59", "#081e34")),
    ("train", "Night Train", "One last lit compartment rolls across the bridge.",
     ("#111438", "#544793", "#f39897", "#ffdbb3", "#7d5c9d", "#452b6e", "#221a4b", "#100e28")),
    ("lake", "At the Quiet Lake", "A tent by the water catches the first light of dawn.",
     ("#145249", "#55b29c", "#e7d598", "#fce097", "#4d9082", "#2c6e69", "#19434e", "#09222a")),
    ("sand", "Gold Dust", "Beyond the dunes, a single cactus stands against the sun.",
     ("#442239", "#e3663b", "#fcbc56", "#ffebaa", "#d36535", "#983e30", "#632036", "#2b1930")),
    ("moon", "Moon Passage", "A lone sail follows the moon home.",
     ("#061437", "#234487", "#ae99dc", "#fff0d9", "#624e94", "#323f7b", "#14274d", "#08132b")),
]


def base(colors):
    frame = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(frame)
    for y in range(H):
        f = min(y/440, 1)
        n = 0 if f < 0.62 else 1
        a, b = [bytes.fromhex(c[1:]) for c in colors[n:n+2]]
        k = f/.62 if not n else (f-.62)/.38
        d.line((0, y, W, y), fill=tuple(round(i+(j-i)*k) for i, j in zip(a, b)))
    return frame


def draw(bg, k, c, t):
    image = bg.copy()
    d = ImageDraw.Draw(image)
    rnd = random.Random(211 + k)
    sun = (840, 615, 912, 710, 900, 875)[k]
    r = (134, 74, 82, 101, 135, 98)[k]
    sy = 255 + 14*sin(t*.4)
    d.ellipse((sun-r, sy-r, sun+r, sy+r), fill=c[3])
    for i in range(64):
        x, y = rnd.randrange(W), rnd.randrange(195)
        radius = rnd.choice((.65, 1, 1.4))
        d.ellipse((x-radius, y-radius, x+radius, y+radius), fill=c[3])
    for j in range(8):
        x = (rnd.randrange(W)+t*(6+j))%1640-240
        y = rnd.randrange(130, 372)
        d.polygon([(x,y), (x+64,y-7), (x+120,y-6), (x+139,y-12),
                   (x+180,y-5), (x+235,y)], fill=c[2])
    for z in range(3):
        points = []
        for x in range(-20,W+30,10):
            u = x+t*(z+1)*5
            y = 353+z*57+sin(u*.013+k+z)*39+cos(u*.028+z)*20+sin(u*.05)*5
            if k in (0, 3, 5):
                y += 84*sin(x/W*pi)-24
            if k in (1, 2):
                y += sin(u*.009+z)*65
            points.append((x, y))
        d.polygon(points+[(W,H),(0,H)],fill=c[z+4])
    if k in (0,3,5):
        d.rectangle((0,442,W,H),fill=c[5])
        for i in range(280):
            y=rnd.randrange(443,690)
            x=rnd.randrange(W)+sin(t*1.6+i)*16
            d.line((x,y,x+rnd.randrange(5,128),y), fill=c[4 if i%2 else 6], width=rnd.randrange(1,5))
        for i in range(95):
            y=rnd.randrange(443,685)
            x=sun+rnd.gauss(0,27+(y-443)*.25)+sin(t+i)*17
            d.line((x,y,x+rnd.randrange(4,64),y),fill=c[3] if i%4==0 else c[2],width=2)
    if k==0:
        d.polygon([(880,493),(938,459),(997,442),(1035,420),(1186,395),(1280,337),(1280,570)],fill=c[6])
        d.polygon([(921,513),(972,458),(1060,429),(1150,428),(1280,379),(1280,640)],fill=c[7])
        x = 1060
        d.polygon([(x-26,426),(x-15,240),(x+15,240),(x+29,426)],fill="#ffe4c0")
        d.polygon([(x,426),(x+2,240),(x+15,240),(x+29,426)],fill="#bf5355")
        for y in (283,360):
            d.rectangle((x-18,y,x+18,y+21),fill="#a13249")
        d.rectangle((x-19,209,x+19,248),fill=c[7])
        d.rectangle((x-14,214,x+14,234),fill="#ffe59a")
        d.polygon([(x-27,210),(x,187),(x+27,210)],fill=c[7])
        d.line((x,190,x,161),fill=c[7],width=3)
        d.rectangle((x-27,237,x+27,245),fill=c[7])
        d.polygon([(1092,398),(1127,369),(1200,387),(1200,438),(1092,437)],fill=c[7])
        for a in range(1107,1180,20):
            d.rectangle((a,398,a+9,411), fill=c[2])
    if k==1:
        for i,(x,y,r) in enumerate([(959,172,78),(750,300,42),(1100,310,25),(390,180,33)]):
            x += t*14
            y += sin(t+i)*8
            for w,fill in [(r,"#d83d31"),(.69*r,"#ffbd46"),(.35*r,"#e85a35")]:
                d.ellipse((x-w,y-r,x+w,y+r),fill=fill)
                d.polygon([(x-w*.88,y+r*.48),(x,y+r*1.35),(x+w*.88,y+r*.48)],fill=fill)
            d.rectangle((x-r*.14,y+r*1.33,x+r*.14,y+r*1.57),fill=c[7])
    if k==2:
        for x in range(0,W+80,114):
            d.rectangle((x,439,x+18,H),fill=c[7])
            d.arc((x,446,x+131,612),180,360,fill=c[7],width=17)
        d.rectangle((0,427,W,453),fill=c[7])
        for i in range(6):
            x = 650-i*155+t*108
            d.rounded_rectangle((x,386,x+152,425),radius=8,fill="#251934")
            for j in range(7):
                d.rectangle((x+10+j*19,397,x+22+j*19,409),fill="#ffd47d")
    if k==3:
        for i in range(160):
            x=rnd.randrange(W)
            if 310 < x < 955:continue
            y=465+rnd.randrange(65)
            d.polygon([(x-22,y),(x,y-rnd.randrange(55,210)),(x+22,y)],fill=c[6])
        d.polygon([(780,615),(902,411),(1086,460),(1160,615)],fill="#ec603a")
        d.polygon([(780,615),(902,411),(1005,615)],fill="#ffc04a")
        d.polygon([(855,615),(900,497),(927,615)],fill=c[7])
    if k==4:
        for x,y,w in [(1000,534,25),(497,617,16),(1100,586,14),(225,552,22)]:
            d.line((x,y,x,y-w*9),fill=c[7],width=w)
            d.line((x-w*2,y-w*7,x-w*2,y-w*4,x+w*2,y-w*4,x+w*2,y-w*6),fill=c[7],width=w-6)
    if k==5:
        x = 902+t*18
        d.polygon([(x-72,520),(x,375),(x,520)],fill=c[3])
        d.polygon([(x+7,520),(x+7,402),(x+68,520)],fill=c[2])
        d.polygon([(x-90,525),(x+84,525),(x+65,548),(x-65,548)],fill=c[7])
    for j in range(6):
        x,y = 580+42*j+t*21,144+sin(j*3.7)*44+sin(t+j)*8
        dy = 6+5*sin(t*5+j)
        d.line((x-13,y-dy,x,y,x+13,y-dy),fill=c[6],width=3)
    return image


def generate(folder):
    titles = []
    for k,(key,title,desc,c) in enumerate(SCENES):
        bg = base(c)
        cmd = ["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720",
               "-r", "25", "-i", "pipe:0", "-f", "lavfi", "-i", f"sine=f={220+55*k}:r=48000:d=6",
               "-af", "volume=0.16,afade=in:d=0.4,afade=out:st=5:d=1", "-c:v", "libx264",
               "-preset", "veryfast", "-threads", "3", "-pix_fmt", "yuv420p", "-c:a", "aac",
               str(folder/(key+".mp4"))]
        with sp.Popen(cmd, stdin=sp.PIPE) as encoder:
            for n in range(150):
                encoder.stdin.write(draw(bg,k,c,n/25).tobytes())
        if encoder.returncode:
            raise RuntimeError("Demo encoder failed")
        row = dict(id=key, title=title, description=desc, audience="family", year=2026,
                   kind="Film", cuts=[[key+".mp4", 0, 6]])
        if k in (1,2,3):
            row.update(kind="Episode", series="On the Road", season=1 if k!=3 else 2)
        titles.append(row)
    titles[0]["cuts"] += [["moon.mp4",.5,5.5],["light.mp4",2,6]]
    (folder/"demo.srt").write_text("1\n00:00:00,300 --> 00:00:02,800\n[A note rings out]\n",encoding="utf-8")
    titles.append({"id":"signal","title":"The Signal","kind":"Short","year":2026,"audience":"family",
                   "from":"light","marks":[5],"focus":.88,"captions":"demo.srt"})
    (folder/"cuts.json").write_text(json.dumps({"version":1,"titles":titles},ensure_ascii=False,indent=2))
