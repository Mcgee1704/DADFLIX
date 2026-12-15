from pathlib import Path
import cairo, os, re, struct
os.chdir(Path(__file__).absolute().parent)
letters=[
(118,"M0 0 L57 0 C99 0 118 20 118 59 L118 117 C118 156 99 176 57 176 L0 176 Z M38 46 L38 130 L92 88 Z"),
(98,"M0 0 L98 0 L98 35 L40 35 L40 71 L88 71 L88 104 L40 104 L40 141 L98 141 L98 176 L0 176 Z"),
(128,"M0 176 L34 0 L94 0 L128 176 L86 176 L81 144 L46 144 L41 176 Z M52 112 L76 112 L64 35 Z"),
(118,"M0 0 L57 0 C99 0 118 20 118 59 L118 117 C118 156 99 176 57 176 L0 176 Z M42 35 L42 141 L55 141 C71 141 76 132 76 114 L76 62 C76 44 71 35 55 35 Z"),
(99,"M0 0 L99 0 L99 36 L42 36 L42 74 L90 74 L90 108 L42 108 L42 176 L0 176 Z"),
(93,"M0 0 L42 0 L42 140 L93 140 L93 176 L0 176 Z"),
(42,"M0 0 L42 0 L42 176 L0 176 Z"),
(126,"M0 0 L45 0 L64 54 L82 0 L125 0 L89 85 L126 176 L81 176 L62 120 L43 176 L0 176 L38 86 Z")]
data=open('glyphs.bin','wb')
for w,path in letters:
    size=(w+60)*3; h=(176+60)*3
    surf=cairo.ImageSurface(cairo.FORMAT_A8,size,h)
    c=cairo.Context(surf); c.scale(3,3);c.translate(30,30)
    for op,ns in re.findall(r'([MLCZ])([^MLCZ]*)',path):
        {'M':c.move_to,'L':c.line_to,'C':c.curve_to,'Z':c.close_path}[op](*map(float,ns.split()))
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD);c.set_source_rgba(1,1,1,1);c.fill();surf.flush()
    data.write(struct.pack('i',w))
    for i in range(h):data.write(bytes(surf.get_data()[surf.get_stride()*i:surf.get_stride()*i+size]))
data.close()
for kids in [False,True]:
    paths=[];x=0
    for i,(w,path) in enumerate(letters):
        if i==1:continue
        color=('#ff565d','#ffbf49','#49d6b7','#6fb0ff','#ffbf49','#49d6b7','#ff565d','#6fb0ff')[i] if kids else '#ff303d'
        paths.append(f'<path fill="{color}" transform="translate({x})" d="{path}"/>')
        x+=w+12
    Path('../Assets/'+('kids' if kids else 'dadflix')+'.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x-12} 176" fill-rule="evenodd">'+''.join(paths)+'</svg>')
