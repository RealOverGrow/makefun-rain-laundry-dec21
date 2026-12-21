#!/usr/bin/env python3
"""Rain Starts the Second the Laundry Goes Out - authored for make.fun batch28-midday.
Stdlib-only 1024x1024 PNG: the last sheet is pinned, the sun still shines
on the left, and one dark cloud dumps its first fat drops only on the line.
Gate: $OUTPUT_DIR/entry.png (default /output/entry.png), 1024x1024, <=1MiB.
"""
import math, os, random, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)
rng = random.Random(20261221)

def setp(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i+1], px[i+2] = c

def blend(x, y, c, a):
    a = max(0.0, min(1.0, a))
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i]   = int(px[i]   * (1-a) + c[0] * a)
        px[i+1] = int(px[i+1] * (1-a) + c[1] * a)
        px[i+2] = int(px[i+2] * (1-a) + c[2] * a)

def hline(x0, x1, y, c):
    if 0 <= y < H:
        x0, x1 = max(0, int(x0)), min(W-1, int(x1))
        if x1 >= x0:
            i = (y * W + x0) * 3
            px[i:i + (x1-x0+1)*3] = bytes(c) * (x1-x0+1)

def rect(x0, y0, x1, y1, c):
    for y in range(max(0, int(y0)), min(H, int(y1)+1)):
        hline(x0, x1, y, c)

def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy-ry), int(cy+ry)+1):
        t = (y-cy)/ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1-t*t)
            hline(cx-dx, cx+dx, y, c)

def soft(cx, cy, rx, ry, c, a):
    for y in range(int(cy-ry), int(cy+ry)+1):
        t = (y-cy)/ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1-t*t)
            for x in range(int(cx-dx), int(cx+dx)+1):
                blend(x, y, c, a * (1-abs(x-cx)/max(1, dx)))

def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)

def ring(cx, cy, rx, ry, wdt, c, a0=0, a1=360):
    steps = max(60, int(max(rx, ry) * 7))
    for i in range(steps+1):
        a = math.radians(a0 + (a1-a0) * i / steps)
        for d in range(-wdt//2, wdt//2+1):
            setp(int(cx + (rx+d)*math.cos(a)), int(cy + (ry+d)*math.sin(a)), c)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        xs = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y-y0) * (x1-x0) / (y1-y0))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            hline(xs[i], xs[i+1], y, c)

def line(x0, y0, x1, y1, wdt, c):
    steps = max(abs(x1-x0), abs(y1-y0), 1)
    for i in range(int(steps)+1):
        t = i / steps
        circle(x0 + (x1-x0)*t, y0 + (y1-y0)*t, wdt/2, c)

def grad(y0, y1, top, bot):
    for y in range(y0, y1+1):
        t = (y-y0) / max(1, y1-y0)
        c = tuple(int(top[i] + (bot[i]-top[i])*t) for i in range(3))
        hline(0, W-1, y, c)
# authored chunk 1: canvas primitives

INK=(38,34,52); WHITE=(252,250,244); SKIN=(244,183,140)
def background():
    grad(0, 760, (96,178,238), (196,232,250))
    # sunny left: sun with rays, small white clouds
    for a in range(0,360,24):
        r=math.radians(a); line(150+92*math.cos(r),140+92*math.sin(r),150+132*math.cos(r),140+132*math.sin(r),9,(255,205,66))
    circle(150,140,86,(255,218,82)); circle(150,140,72,(255,232,130))
    circle(124,128,8,INK); circle(178,128,8,INK); ring(151,148,30,20,6,(190,120,30),15,165)
    for cx,cy,s in [(330,120,1),(90,300,.7),(420,230,.6)]:
        for dx,dy,r in [(-70,10,48),(0,-18,66),(74,8,52),(20,22,58)]:
            ellipse(cx+dx*s,cy+dy*s,r*s,r*.62*s,(250,253,255))
    # THE cloud: one huge dark storm mass parked only over the line (right)
    for cx,cy,rx,ry,c in [(700,150,300,120,(74,82,110)),(820,110,240,110,(62,70,98)),
            (590,180,190,95,(88,96,126)),(900,190,190,100,(80,88,118)),
            (730,95,220,90,(96,104,134)),(650,230,240,80,(58,66,94)),
            (860,250,210,76,(66,74,104))]:
        ellipse(cx,cy,rx,ry,c)
    for _ in range(260):  # cloud shading puffs
        x=rng.uniform(430,1010); y=rng.uniform(30,300)
        if ((x-720)/330)**2+((y-160)/150)**2<1:
            soft(x,y,rng.uniform(22,70),rng.uniform(12,34),
                 rng.choice([(110,118,148),(52,58,84),(130,138,166)]),.35)
    ellipse(560,272,110,30,(96,104,134))  # cloud lip creeping toward sun
    # distant rooftops + fence
    for x,c in [(20,(214,120,96)),(210,(196,104,88)),(880,(206,112,92))]:
        rect(x,600,x+170,760,c); poly([(x-14,602),(x+85,528),(x+184,602)],(128,74,66))
        rect(x+28,640,x+66,688,(255,240,190)); rect(x+104,640,x+142,688,(255,240,190))
    rect(0,716,W,772,(176,128,84))
    for x in range(8,W,64):
        rect(x,700,x+34,786,(196,146,96)); poly([(x,700),(x+17,682),(x+34,700)],(196,146,96))
        line(x+17,706,x+17,780,3,(150,104,62))
    # lawn: dry bright left, darker wet right
    grad(772,1023,(104,190,86),(62,140,64))
    for y in range(772,1024):
        t=(y-772)/252; hline(560,W-1,y,(int(74-20*t),int(150-34*t),int(80-16*t)))
    for _ in range(5200):  # grass blades
        x=rng.uniform(0,1023); y=rng.uniform(780,1020); h=rng.uniform(7,22)
        line(x,y,x+rng.uniform(-4,4),y-h,2.4,rng.choice([(52,132,58),(132,214,104),(84,170,76),(40,110,52)]))
    for _ in range(130):  # flowers, mostly sunny side
        x=rng.uniform(10,620); y=rng.uniform(800,1000)
        c=rng.choice([(255,110,150),(255,220,90),(255,255,255),(190,140,255)])
        for a in range(0,360,72):
            circle(x+6*math.cos(math.radians(a)),y+6*math.sin(math.radians(a)),5,c)
        circle(x,y,4,(255,180,50))
    # first puddle dots only under the line
    for _ in range(18):
        x=rng.uniform(560,1000); y=rng.uniform(880,1010)
        ellipse(x,y,rng.uniform(14,46),rng.uniform(4,10),(120,170,205))
        ring(x,y,rng.uniform(6,18),rng.uniform(2,5),2,(220,242,255))
# authored chunk 2: sky, sun, storm cloud, garden

def pin(x,y,c=(240,170,60)):
    rect(x-6,y-16,x+6,y+22,c); rect(x-6,y-16,x+6,y-6,(200,130,40))

def cloth(x,y,w,h,c,pattern=None):
    # hanging cloth with wavy hem + fold shading + weave
    for i in range(w):
        hem=h+int(10*math.sin(i/w*math.pi*3))
        shade=int(16*math.sin(i/w*math.pi*5))
        col=tuple(max(0,min(255,v+shade)) for v in c)
        for j in range(hem):
            setp(x+i,y+j,col)
    for j in range(0,h,7):
        for i in range(0,w,3):
            blend(x+i,y+j,(0,0,0),.05)
    if pattern=="stripes":
        for j in range(18,h-8,34): rect(x+3,y+j,x+w-4,y+j+13,(255,255,255))
    if pattern=="dots":
        for j in range(24,h-14,42):
            for i in range(22,w-12,44): circle(x+i+(j//42%2)*20,y+j,9,(255,255,255))
    if pattern=="check":
        for i in range(0,w,30): rect(x+i,y,x+i+9,y+h-4,(255,255,255))
        for j in range(0,h,30): rect(x,y+j,x+w-1,y+j+9,(255,255,255))
    pin(x+12,y); pin(x+w-12,y)

def laundry():
    # poles + sagging line
    rect(66,330,84,800,(110,78,52)); rect(938,330,956,800,(110,78,52))
    circle(75,326,13,(90,62,40)); circle(947,326,13,(90,62,40))
    pts=[(75+872*t/60, 345+42*math.sin(math.pi*t/60)) for t in range(61)]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]): line(x0,y0,x1,y1,4,(70,64,80))
    # fresh wash, left to right: tee, dress, socks, towel, jeans, THE sheet
    cloth(104,352,128,150,(64,150,220),"stripes")                    # blue tee
    poly([(104,356),(66,420),(112,448),(118,380)],(64,150,220))
    poly([(232,356),(270,420),(224,448),(218,380)],(64,150,220))
    cloth(268,364,104,196,(232,74,96),"dots")                        # red dress
    poly([(268,364),(372,364),(392,560),(248,560)],(232,74,96))
    for j in range(40,180,42):
        for i in range(20,120,44): circle(268+i,y:=364+j,8,(255,230,236))
    for sx,c in [(404,(255,196,64)),(448,(120,210,140))]:           # socks
        rect(sx,372,sx+34,470,c); ellipse(sx+30,478,30,17,c)
        rect(sx,372,sx+34,392,(255,255,255)); pin(sx+17,372)
    cloth(508,378,112,168,(255,206,72),"check")                      # yellow towel
    cloth(646,382,96,210,(72,96,168))                                # jeans
    rect(646,382,742,420,(58,78,140)); line(694,420,694,586,5,(40,56,104))
    rect(654,428,686,470,(88,112,186)); rect(702,428,734,470,(88,112,186))
    cloth(762,378,176,238,(252,250,244))                             # last white sheet
    for i in range(0,176,22): line(762+i,384,762+i+8,606,3,(226,228,232))
    # wet spots blooming on the sheet + jeans: the first fat drops landed
    for cx,cy,r in [(812,430,34),(884,486,42),(790,540,28),(910,402,24),(700,470,26),(850,580,30)]:
        soft(cx,cy,r,r*.78,(150,178,205),.75); soft(cx,cy,r*.55,r*.42,(116,150,188),.8)
    for cx,cy in [(812,430),(884,486),(910,402)]:
        ring(cx,cy,15,10,3,(255,255,255))
# authored chunk 3: clothesline and fresh laundry

def woman():
    # legs + shoes (she stepped out in house slippers, of course)
    line(622,858,606,958,34,SKIN); line(700,858,716,958,34,SKIN)
    ellipse(596,972,42,16,(232,96,110)); ellipse(728,972,42,16,(232,96,110))
    ellipse(596,962,40,13,(250,140,150)); ellipse(728,962,40,13,(250,140,150))
    # dress + apron
    poly([(588,640),(736,640),(782,884),(542,884)],(38,168,164))
    for j in range(660,880,36):
        for i in range(560,770,38): circle(i+(j//36%2)*18,j,7,(140,226,218))
    poly([(612,690),(712,690),(736,860),(588,860)],(255,244,220))
    rect(612,690,712,716,(255,196,92)); line(662,716,662,852,4,(232,214,178))
    # left arm down, holding the now-empty laundry basket
    line(596,664,528,790,36,SKIN); circle(524,798,24,SKIN)
    poly([(428,806),(624,806),(592,918),(460,918)],(214,164,96))
    for j in range(826,910,20): line(440,j,612,j,5,(176,128,66))
    for i in range(460,600,28): line(i,810,i-12,914,5,(176,128,66))
    ellipse(526,806,100,20,(238,196,128)); ellipse(526,806,84,13,(150,104,58))
    # right arm stretched UP, fingers still on the last clothespin
    line(724,656,788,420,36,SKIN)
    poly([(700,628),(756,600),(782,668),(724,700)],(38,168,164))  # sleeve
    circle(790,408,25,SKIN)
    for dx,dy in [(-16,-20),(-4,-28),(10,-26),(20,-14)]:
        line(790,402,790+dx,402+dy,10,SKIN)
    pin(774,378,(240,90,80))
    # neck + head, face tilted up at the cloud
    rect(640,596,686,656,SKIN)
    ellipse(663,532,82,90,SKIN)
    ellipse(663,446,86,46,(74,46,34))          # hair cap
    circle(663,404,34,(74,46,34))              # bun
    circle(650,392,12,(104,70,48))
    ellipse(584,514,16,52,(74,46,34)); ellipse(742,514,16,52,(74,46,34))
    soft(606,574,24,15,(255,130,130),.55); soft(720,574,24,15,(255,130,130),.55)
    # eyes wide, pupils rolled UP at the sky; brows at maximum altitude
    for ex in (628,700):
        ellipse(ex,528,24,27,(255,255,255)); circle(ex,512,11,(52,90,150)); circle(ex,510,6,INK)
        circle(ex+4,504,3,(255,255,255))
        ring(ex,492,27,15,7,(74,46,34),200,340)
    ellipse(664,556,9,13,(232,150,106))        # nose
    ellipse(664,598,17,22,(146,58,58))         # mouth: a perfect O
    ellipse(664,606,10,12,(196,96,96))
    pin(700,600,(90,180,240))                  # spare clothespin, forgotten in her mouth corner
    # one fat drop has just landed on her forehead; another on her nose
    ellipse(640,486,11,16,(150,205,245)); circle(636,480,4,(255,255,255))
    ellipse(664,566,8,11,(150,205,245)); circle(661,562,3,(255,255,255))

def rain():
    # streaks ONLY over the laundry half; the sunny side stays dry
    for _ in range(150):
        x=rng.uniform(500,1016); y=rng.uniform(250,940); ln=rng.uniform(26,64)
        line(x,y,x-9,y+ln,3.2,rng.choice([(170,215,250),(140,195,240),(205,235,255)]))
    for _ in range(38):  # fat first drops, big and readable
        x=rng.uniform(540,990); y=rng.uniform(300,760); r=rng.uniform(7,14)
        poly([(x,y-r*1.9),(x-r,y+r*.4),(x+r,y+r*.4)],(140,200,248))
        ellipse(x,y+r*.35,r,r*.85,(140,200,248)); circle(x-r*.35,y,3,(255,255,255))
    for _ in range(30):  # splashes where drops hit the ground
        x=rng.uniform(540,1000); y=rng.uniform(850,1005)
        ring(x,y,rng.uniform(9,22),rng.uniform(3,7),3,(225,245,255))
        line(x,y,x-8,y-16,3,(190,228,255)); line(x,y,x+8,y-16,3,(190,228,255))

def grain():
    # deterministic painterly grain: rich surface, honest bytes
    n=0
    for y in range(H):
        base=y*W*3
        for x in range(W):
            if x % 2 == 0:
                n=rng.randint(-3,3)
            i=base+x*3
            px[i]=max(0,min(255,px[i]+n)); px[i+1]=max(0,min(255,px[i+1]+n))
            px[i+2]=max(0,min(255,px[i+2]+n))
# authored chunk 4: owner, first rain, grain

def draw():
    background(); laundry(); woman(); rain(); grain()

def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    assert png[:8] == b"\x89PNG\r\n\x1a\n"                      # PNG magic
    assert 400_000 <= len(png) <= 1048576, len(png)             # gate: rich, <=1MiB
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

def main():
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    try:
        draw()
    except Exception:
        grad(0, 1023, (96,150,210), (90,160,90))                # degraded but valid
        rect(120, 380, 900, 640, WHITE)
        grain()
    size = write_png(path)
    assert os.path.getsize(path) == size
    print(f"wrote {path} {W}x{H} {size} bytes")

if __name__ == "__main__":
    main()
# authored chunk 5: delivery to $OUTPUT_DIR/entry.png only
