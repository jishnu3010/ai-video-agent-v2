"""
Video Agent - Whiteboard v3
============================
✅ NO subtitles
✅ Rich detailed illustrations (much more complex drawings)
✅ Smooth hand DRAW-IN animation (marker traces each stroke)
✅ Smooth hand ERASE animation (eraser wipes away between scenes)
✅ Realistic hand PNG overlay follows the drawing tip
"""

import os
import math
import time
import textwrap
import requests
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

try:
    from moviepy.editor import AudioFileClip, concatenate_videoclips, VideoClip
    from moviepy.video.fx.fadein  import fadein
    from moviepy.video.fx.fadeout import fadeout
    MOVIEPY_V2 = False
except ImportError:
    from moviepy import AudioFileClip, concatenate_videoclips, VideoClip
    MOVIEPY_V2 = True

FPS            = 24
HAND_PNG_PATH  = os.path.join(os.path.dirname(__file__), "assets", "hand.png")
ERASER_PNG_PATH= os.path.join(os.path.dirname(__file__), "assets", "eraser.png")
WIDTH = HEIGHT = 0

# ── Whiteboard colours ────────────────────────────────────────
WB_BG    = (252, 250, 245)
WB_LINE  = (220, 218, 213)
WB_SHADOW= (230, 228, 222)

TOPIC_COLORS = {
    "neural_network": {"ink":(25,70,190),  "hi":(0,170,255),   "acc":(200,225,255), "fill":(230,242,255)},
    "code":           {"ink":(15,130,55),  "hi":(40,200,75),   "acc":(190,240,200), "fill":(230,250,235)},
    "audio":          {"ink":(190,70,15),  "hi":(255,140,20),  "acc":(255,215,170), "fill":(255,240,220)},
    "video":          {"ink":(150,0,190),  "hi":(210,70,245),  "acc":(238,195,255), "fill":(248,230,255)},
    "growth":         {"ink":(15,150,55),  "hi":(70,210,95),   "acc":(195,242,205), "fill":(228,250,232)},
    "idea":           {"ink":(190,140,0),  "hi":(255,195,0),   "acc":(255,238,170), "fill":(255,248,210)},
    "future":         {"ink":(35,55,210),  "hi":(90,120,255),  "acc":(198,208,255), "fill":(228,233,255)},
    "network":        {"ink":(15,150,190), "hi":(40,200,235),  "acc":(185,238,248), "fill":(220,248,255)},
    "productivity":   {"ink":(75,35,195),  "hi":(155,75,250),  "acc":(218,198,255), "fill":(238,228,255)},
    "cloud":          {"ink":(25,120,195), "hi":(70,170,250),  "acc":(198,228,255), "fill":(228,242,255)},
    "search":         {"ink":(195,45,45),  "hi":(250,95,75),   "acc":(255,208,198), "fill":(255,235,230)},
    "intelligence":   {"ink":(55,35,175),  "hi":(125,75,250),  "acc":(218,208,255), "fill":(238,230,255)},
    "flowchart":      {"ink":(15,145,145), "hi":(45,205,195),  "acc":(188,242,238), "fill":(220,248,245)},
    "security":       {"ink":(175,35,35),  "hi":(235,75,55),   "acc":(255,202,198), "fill":(255,230,228)},
    "data":           {"ink":(15,85,185),  "hi":(55,155,250),  "acc":(198,222,255), "fill":(228,240,255)},
    "education":      {"ink":(175,95,0),   "hi":(235,155,15),  "acc":(255,228,175), "fill":(255,242,210)},
    "dollar":         {"ink":(15,155,75),  "hi":(55,215,115),  "acc":(198,242,212), "fill":(228,250,235)},
    "smartphone":     {"ink":(45,45,175),  "hi":(95,125,250),  "acc":(208,212,255), "fill":(232,235,255)},
    "globe":          {"ink":(15,95,195),  "hi":(55,155,250),  "acc":(198,222,255), "fill":(228,242,255)},
    "trophy":         {"ink":(175,125,0),  "hi":(235,185,15),  "acc":(255,232,175), "fill":(255,244,212)},
    "target":         {"ink":(195,25,25),  "hi":(250,65,45),   "acc":(255,200,195), "fill":(255,228,225)},
    "chat_bubble":    {"ink":(15,155,195), "hi":(45,205,240),  "acc":(188,238,255), "fill":(220,246,255)},
    "pie_chart":      {"ink":(185,45,115), "hi":(250,85,155),  "acc":(255,208,232), "fill":(255,232,245)},
}
DEFAULT_COLORS = {"ink":(40,40,40), "hi":(100,100,100), "acc":(200,200,200), "fill":(240,240,240)}

def C(topic): return TOPIC_COLORS.get(topic, DEFAULT_COLORS)


# ─────────────────────────────────────────────────────────────
# FORMAT
# ─────────────────────────────────────────────────────────────
def ask_format():
    print("\n" + "="*54)
    print("   SELECT VIDEO FORMAT")
    print("="*54)
    print("  1.  9:16  Vertical   (1080x1920)  Reels/Shorts")
    print("  2. 16:9   Full HD    (1920x1080)  YouTube HD")
    print("  3. 16:9   Standard   (1280x720)   YouTube Lite")
    print("="*54)
    while True:
        c = input("  Enter 1, 2 or 3: ").strip()
        if c=="1": return {"width":1080,"height":1920,"label":"9:16 Vertical"}
        if c=="2": return {"width":1920,"height":1080,"label":"16:9 Full HD"}
        if c=="3": return {"width":1280,"height":720, "label":"16:9 Standard"}
        print("  Please enter 1, 2 or 3.")

def get_font(size, bold=False):
    for p in [
        "C:/Windows/Fonts/arialbd.ttf"  if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
            else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]:
        if os.path.exists(p):
            try: return ImageFont.truetype(p, size)
            except: continue
    return ImageFont.load_default()

def lw(h): return max(2, int(h*0.004))


# ─────────────────────────────────────────────────────────────
# STROKE SYSTEM  — every illustration is a list of strokes
# A stroke = {"pts": [(x,y),...], "width": int, "color": (r,g,b),
#             "fill": None|(r,g,b), "shape": "line"|"ellipse"|"rect"|"poly"}
# ─────────────────────────────────────────────────────────────

def render_strokes(strokes, W, H, progress=1.0, bg=None):
    """
    Render strokes onto a fresh RGBA canvas.
    progress 0→1 reveals strokes one by one with a partial last stroke.
    """
    img  = Image.new("RGBA", (W, H), (255,255,255,0) if bg is None else (*bg,255))
    draw = ImageDraw.Draw(img, "RGBA")

    n = len(strokes)
    if n == 0 or progress <= 0:
        return img

    fully_done  = int(progress * n)
    partial_frac= (progress * n) - fully_done

    for i, s in enumerate(strokes):
        if i > fully_done:
            break
        col   = s.get("color", (30,30,30))
        fill  = s.get("fill")
        w_    = s.get("width", 2)
        shape = s.get("shape","line")
        pts   = s["pts"]

        if i == fully_done and fully_done < n:
            # partial stroke
            if len(pts) < 2:
                continue
            end_idx = max(1, int(len(pts) * partial_frac))
            pts = pts[:end_idx]

        if shape == "ellipse" and len(pts) == 2:
            if fill:
                draw.ellipse([pts[0], pts[1]], fill=(*fill,200), outline=(*col,255), width=w_)
            else:
                draw.ellipse([pts[0], pts[1]], outline=(*col,255), width=w_)
        elif shape == "rect" and len(pts) == 2:
            r_ = s.get("radius", 0)
            if r_:
                if fill:
                    draw.rounded_rectangle([pts[0],pts[1]], radius=r_, fill=(*fill,200), outline=(*col,255), width=w_)
                else:
                    draw.rounded_rectangle([pts[0],pts[1]], radius=r_, outline=(*col,255), width=w_)
            else:
                if fill:
                    draw.rectangle([pts[0],pts[1]], fill=(*fill,200), outline=(*col,255), width=w_)
                else:
                    draw.rectangle([pts[0],pts[1]], outline=(*col,255), width=w_)
        elif shape == "poly":
            if fill:
                draw.polygon(pts, fill=(*fill,200), outline=(*col,255))
            else:
                draw.polygon(pts, outline=(*col,255))
        elif shape == "arc":
            draw.arc(pts[:2] if len(pts)>=2 else pts,
                     start=s.get("start",0), end=s.get("end",360),
                     fill=(*col,255), width=w_)
        elif shape == "pieslice":
            draw.pieslice(pts[:2] if len(pts)>=2 else pts,
                          start=s.get("start",0), end=s.get("end",360),
                          fill=(*fill,200) if fill else (*col,80),
                          outline=(*col,255))
        elif shape == "text":
            draw.text(pts[0], s.get("text",""), font=s.get("font"), fill=(*col,255))
        else:
            if len(pts) >= 2:
                draw.line(pts, fill=(*col,255), width=w_)

    return img


def tip_position(strokes, progress):
    """Return (x,y) of the current drawing tip."""
    n = len(strokes)
    if n == 0 or progress <= 0:
        return (0, 0)
    fully_done   = int(progress * n)
    partial_frac = (progress * n) - fully_done
    idx = min(fully_done, n-1)
    pts = strokes[idx]["pts"]
    if not pts:
        return (0,0)
    if strokes[idx].get("shape") in ("ellipse","rect","arc","pieslice"):
        return pts[0]
    end_i = max(0, int(len(pts)*partial_frac)-1)
    return pts[end_i]


# ─────────────────────────────────────────────────────────────
# ILLUSTRATION BUILDERS  (return list-of-strokes)
# ─────────────────────────────────────────────────────────────

def build_neural_network_strokes(W, H, col):
    INK, HI, ACC, FILL = col["ink"], col["hi"], col["acc"], col["fill"]
    s   = []
    LW  = lw(H)

    layers = [
        [int(H*0.22), int(H*0.45), int(H*0.68)],
        [int(H*0.14), int(H*0.31), int(H*0.49), int(H*0.67)],
        [int(H*0.30), int(H*0.60)],
    ]
    xs = [int(W*0.16), int(W*0.50), int(W*0.84)]
    r  = int(H*0.055)

    # Connection lines first
    for li in range(len(layers)-1):
        for y1 in layers[li]:
            for y2 in layers[li+1]:
                s.append({"pts":[(xs[li],y1),(xs[li+1],y2)], "color":ACC, "width":max(1,LW-1), "shape":"line"})

    # Node fills + outlines
    for li,(x,ys) in enumerate(zip(xs,layers)):
        for y in ys:
            s.append({"pts":[(x-r,y-r),(x+r,y+r)], "color":INK, "fill":FILL, "width":LW, "shape":"ellipse"})
            s.append({"pts":[(x-r//3,y-r//3),(x+r//3,y+r//3)], "color":HI, "fill":HI, "width":1, "shape":"ellipse"})

    # Signal pulses (animated dots along edges — drawn as small circles)
    for xi,x in enumerate(xs):
        for y in layers[xi]:
            s.append({"pts":[(x-r*2,y-r*2),(x+r*2,y+r*2)], "color":HI, "fill":None, "width":max(1,LW-1), "shape":"ellipse"})

    # Labels
    font = get_font(int(H*0.055))
    bold = get_font(int(H*0.070), bold=True)
    for x,label in zip(xs,["Input","Hidden","Output"]):
        s.append({"pts":[(x-30,int(H*0.80))],"color":INK,"shape":"text","text":label,"font":font})
    s.append({"pts":[(int(W*0.22),int(H*0.04))],"color":INK,"shape":"text","text":"Neural Network","font":bold})
    return s


def build_growth_chart_strokes(W, H, col):
    INK, HI, ACC, FILL = col["ink"], col["hi"], col["acc"], col["fill"]
    s  = []
    LW = lw(H)
    pad  = int(W*0.12)
    base = int(H*0.80)
    cw   = W - 2*pad
    ch   = int(H*0.62)

    # Grid
    for gi in range(1,6):
        gy = base - int(gi*ch/5)
        s.append({"pts":[(pad,gy),(W-pad,gy)],"color":ACC,"width":1,"shape":"line"})

    # Axes
    s.append({"pts":[(pad,int(H*0.12)),(pad,base)],"color":INK,"width":LW,"shape":"line"})
    s.append({"pts":[(pad,base),(W-pad,base)],"color":INK,"width":LW,"shape":"line"})

    # Area fill under curve (polygon)
    pts_data = [(0.0,0.08),(0.10,0.12),(0.22,0.20),(0.36,0.32),
                (0.52,0.50),(0.68,0.68),(0.85,0.82),(1.0,0.92)]
    coords = [(pad+int(px*cw), base-int(py*ch)) for px,py in pts_data]
    fill_poly = [(pad,base)] + coords + [(coords[-1][0],base)]
    s.append({"pts":fill_poly,"color":ACC,"fill":FILL,"shape":"poly"})

    # Curve line
    for i in range(len(coords)-1):
        s.append({"pts":[coords[i],coords[i+1]],"color":HI,"width":LW+2,"shape":"line"})

    # Data points
    for cx2,cy2 in coords:
        s.append({"pts":[(cx2-7,cy2-7),(cx2+7,cy2+7)],"color":HI,"fill":HI,"width":LW,"shape":"ellipse"})
        s.append({"pts":[(cx2-4,cy2-4),(cx2+4,cy2+4)],"color":(255,255,255),"fill":(255,255,255),"width":1,"shape":"ellipse"})

    # Arrowheads
    s.append({"pts":[(pad,int(H*0.10)),(pad-7,int(H*0.16)),(pad+7,int(H*0.16))],"color":INK,"fill":INK,"shape":"poly"})
    s.append({"pts":[(W-pad+4,base),(W-pad-9,base-6),(W-pad-9,base+6)],"color":INK,"fill":INK,"shape":"poly"})

    font = get_font(int(H*0.048))
    bold = get_font(int(H*0.070), bold=True)
    s.append({"pts":[(pad+6,int(H*0.14))],"color":INK,"shape":"text","text":"Value","font":font})
    s.append({"pts":[(W-pad-int(W*0.16),base+int(H*0.05))],"color":INK,"shape":"text","text":"Time","font":font})
    s.append({"pts":[(int(W*0.32),int(H*0.03))],"color":INK,"shape":"text","text":"📈 Growth Chart","font":bold})
    return s


def build_lightbulb_strokes(W, H, col):
    INK, HI, ACC, FILL = col["ink"], col["hi"], col["acc"], col["fill"]
    s  = []
    LW = lw(H)
    cx = W//2
    r  = int(H*0.24)
    ty = int(H*0.10)

    # Glow rings
    for gr in range(4,0,-1):
        rg = r + gr*int(H*0.03)
        s.append({"pts":[(cx-rg,ty-gr*4),(cx+rg,ty+2*r+gr*4)],
                  "color":ACC,"fill":ACC,"shape":"ellipse"})

    # Bulb fill
    s.append({"pts":[(cx-r,ty),(cx+r,ty+2*r)],
              "color":HI,"fill":FILL,"width":LW+1,"shape":"ellipse"})

    # Inner glow highlight
    s.append({"pts":[(cx-int(r*0.5),ty+int(r*0.3)),(cx+int(r*0.1),ty+int(r*0.8))],
              "color":(255,255,255),"fill":(255,255,255),"shape":"ellipse"})

    # Sides to neck
    neck_y = ty + r
    base_y = int(H*0.60)
    s.append({"pts":[(cx-r,neck_y),(cx-int(W*0.10),base_y)],"color":INK,"width":LW,"shape":"line"})
    s.append({"pts":[(cx+r,neck_y),(cx+int(W*0.10),base_y)],"color":INK,"width":LW,"shape":"line"})

    # Base bands
    for i in range(3):
        y_ = base_y + i*int(H*0.055)
        s.append({"pts":[(cx-int(W*0.10),y_),(cx+int(W*0.10),y_+int(H*0.048))],
                  "color":INK,"fill":ACC,"width":LW,"shape":"rect","radius":int(H*0.015)})

    # Rays
    for angle,length in [(90,0.10),(55,0.08),(125,0.08),(30,0.06),(150,0.06),(90+180,0.05)]:
        rad = math.radians(angle)
        x1 = cx + int(math.cos(rad)*r*0.8)
        y1 = ty+r - int(math.sin(rad)*r*0.8)
        x2 = cx + int(math.cos(rad)*(r+int(H*length)))
        y2 = ty+r - int(math.sin(rad)*(r+int(H*length)))
        s.append({"pts":[(x1,y1),(x2,y2)],"color":HI,"width":LW,"shape":"line"})

    # Filament inside
    mx = cx
    fy1,fy2 = ty+int(r*0.6), ty+int(r*1.3)
    for fx_off in [-int(W*0.02),0,int(W*0.02)]:
        s.append({"pts":[(mx+fx_off,fy1),(mx+fx_off,fy2)],"color":HI,"width":max(1,LW-1),"shape":"line"})
    s.append({"pts":[(mx-int(W*0.02),fy1),(mx+int(W*0.02),fy1)],"color":HI,"width":max(1,LW-1),"shape":"line"})
    s.append({"pts":[(mx-int(W*0.02),fy2),(mx+int(W*0.02),fy2)],"color":HI,"width":max(1,LW-1),"shape":"line"})

    bold = get_font(int(H*0.075), bold=True)
    s.append({"pts":[(cx-int(W*0.08),int(H*0.88))],"color":INK,"shape":"text","text":"IDEA","font":bold})
    return s


def build_rocket_strokes(W, H, col):
    INK, HI, ACC, FILL = col["ink"], col["hi"], col["acc"], col["fill"]
    s  = []
    LW = lw(H)
    cx = W//2

    # Exhaust flames
    for i,(ox,oy,scale,fcol) in enumerate([
        (0, int(H*0.82), 1.0, (255,120,20)),
        (-int(W*0.05), int(H*0.86), 0.6, (255,200,60)),
        (int(W*0.05),  int(H*0.86), 0.6, (255,80,10)),
    ]):
        pts = [(cx+ox, int(H*0.70)),
               (cx+ox-int(W*0.06*scale), oy),
               (cx+ox, oy-int(H*0.04*scale)),
               (cx+ox+int(W*0.06*scale), oy)]
        s.append({"pts":pts,"color":fcol,"fill":fcol,"shape":"poly"})

    # Body
    s.append({"pts":[(cx-int(W*0.13),int(H*0.14)),(cx+int(W*0.13),int(H*0.72))],
              "color":INK,"fill":FILL,"width":LW+1,"shape":"ellipse"})

    # Stripe on body
    s.append({"pts":[(cx-int(W*0.13),int(H*0.42)),(cx+int(W*0.13),int(H*0.56))],
              "color":HI,"fill":ACC,"width":1,"shape":"ellipse"})

    # Nose cone
    s.append({"pts":[(cx,int(H*0.05)),(cx-int(W*0.13),int(H*0.20)),(cx+int(W*0.13),int(H*0.20))],
              "color":INK,"fill":HI,"shape":"poly"})

    # Left fin
    s.append({"pts":[(cx-int(W*0.13),int(H*0.52)),
                     (cx-int(W*0.28),int(H*0.72)),
                     (cx-int(W*0.13),int(H*0.68))],
              "color":INK,"fill":ACC,"shape":"poly"})
    # Right fin
    s.append({"pts":[(cx+int(W*0.13),int(H*0.52)),
                     (cx+int(W*0.28),int(H*0.72)),
                     (cx+int(W*0.13),int(H*0.68))],
              "color":INK,"fill":ACC,"shape":"poly"})

    # Window
    wr = int(H*0.080)
    wy = int(H*0.33)
    s.append({"pts":[(cx-wr,wy-wr),(cx+wr,wy+wr)],"color":INK,"fill":HI,"width":LW,"shape":"ellipse"})
    s.append({"pts":[(cx-wr//2,wy-wr//2),(cx+wr//2,wy+wr//2)],"color":(255,255,255),"fill":(255,255,255),"shape":"ellipse"})

    # Stars around
    for sx_,sy_,sr in [(int(W*0.10),int(H*0.08),6),(int(W*0.85),int(H*0.12),5),
                        (int(W*0.08),int(H*0.35),4),(int(W*0.90),int(H*0.30),7)]:
        star_pts = []
        for si in range(10):
            ang  = math.radians(si*36-90)
            srad = sr if si%2==0 else sr*0.4
            star_pts.append((sx_+srad*math.cos(ang), sy_+srad*math.sin(ang)))
        s.append({"pts":star_pts,"color":HI,"fill":HI,"shape":"poly"})

    bold = get_font(int(H*0.075), bold=True)
    s.append({"pts":[(cx-int(W*0.12),int(H*0.88))],"color":INK,"shape":"text","text":"FUTURE","font":bold})
    return s


def build_code_strokes(W, H, col):
    INK, HI, ACC, FILL = col["ink"], col["hi"], col["acc"], col["fill"]
    s  = []
    LW = lw(H)

    # Monitor body
    mx,my = int(W*0.06),int(H*0.06)
    mw,mh = int(W*0.88),int(H*0.64)
    s.append({"pts":[(mx,my),(mx+mw,my+mh)],"color":INK,"fill":(30,30,30),"width":LW+1,"shape":"rect","radius":int(H*0.025)})

    # Screen area
    sx,sy = mx+int(W*0.03),my+int(H*0.09)
    sw,sh = int(W*0.82),int(H*0.50)
    s.append({"pts":[(sx,sy),(sx+sw,sy+sh)],"color":(50,60,80),"fill":(18,20,30),"width":LW,"shape":"rect","radius":int(H*0.015)})

    # Title bar dots
    for ci,(dcol) in enumerate([(255,80,80),(255,200,0),(80,220,80)]):
        dx = sx+int(W*0.03)+ci*int(W*0.04)
        dy = sy+int(H*0.025)
        dr = int(H*0.015)
        s.append({"pts":[(dx-dr,dy-dr),(dx+dr,dy+dr)],"color":dcol,"fill":dcol,"shape":"ellipse"})

    # Code lines (colored syntax)
    font_code = get_font(int(H*0.038))
    code_lines = [
        ("def ai_magic(data):",      HI),
        ("    result = model(data)", (200,230,255)),
        ("    if result > 0.9:",     ACC),
        ('        return "✨ WOW"',  (255,200,100)),
        ("    return result",        (200,230,255)),
        ("",                         INK),
        ("# Running...",             (100,150,100)),
    ]
    for li,(txt,tcol) in enumerate(code_lines):
        y_ = sy+int(H*0.09)+li*int(H*0.068)
        if y_ < sy+sh-int(H*0.03):
            s.append({"pts":[(sx+int(W*0.03),y_)],"color":tcol,"shape":"text","text":txt,"font":font_code})

    # Cursor blink line
    cursor_y = sy+int(H*0.09)+int(len(code_lines)*0.6)*int(H*0.068)
    s.append({"pts":[(sx+int(W*0.03),cursor_y),(sx+int(W*0.03)+int(W*0.015),cursor_y)],
              "color":(255,255,255),"width":LW+1,"shape":"line"})

    # Stand + base
    scx = W//2
    s.append({"pts":[(scx,my+mh),(scx,int(H*0.82))],"color":INK,"width":LW,"shape":"line"})
    s.append({"pts":[(int(W*0.28),int(H*0.82)),(int(W*0.72),int(H*0.82))],"color":INK,"width":LW+1,"shape":"line"})

    bold = get_font(int(H*0.070), bold=True)
    s.append({"pts":[(int(W*0.35),int(H*0.88))],"color":INK,"shape":"text","text":"CODE","font":bold})
    return s


def build_brain_strokes(W, H, col):
    INK, HI, ACC, FILL = col["ink"], col["hi"], col["acc"], col["fill"]
    s  = []
    LW = lw(H)
    cx,cy = W//2, int(H*0.44)

    # Left hemisphere fill
    s.append({"pts":[(cx-int(W*0.38),cy-int(H*0.30)),(cx+int(W*0.04),cy+int(H*0.30))],
              "color":INK,"fill":FILL,"width":LW,"shape":"ellipse"})
    # Right hemisphere fill
    s.append({"pts":[(cx-int(W*0.04),cy-int(H*0.30)),(cx+int(W*0.38),cy+int(H*0.30))],
              "color":INK,"fill":FILL,"width":LW,"shape":"ellipse"})

    # Wrinkle curves — left
    for yi in range(4):
        y_ = cy - int(H*0.18) + yi*int(H*0.12)
        xs2= cx-int(W*0.30)
        s.append({"pts":[(xs2,y_-int(H*0.06),xs2+int(W*0.26),y_+int(H*0.06))],
                  "color":HI,"shape":"arc","start":0,"end":180,"width":max(1,LW-1)})
        # Re-format for arc
        s[-1]["pts"] = [xs2, y_-int(H*0.06), xs2+int(W*0.26), y_+int(H*0.06)]

    # Wrinkle curves — right
    for yi in range(4):
        y_ = cy - int(H*0.18) + yi*int(H*0.12)
        xs3 = cx+int(W*0.04)
        s.append({"pts":[xs3, y_-int(H*0.06), xs3+int(W*0.26), y_+int(H*0.06)],
                  "color":HI,"shape":"arc","start":180,"end":360,"width":max(1,LW-1)})

    # Top connector
    s.append({"pts":[cx-int(W*0.10),cy-int(H*0.32),cx+int(W*0.10),cy-int(H*0.12)],
              "color":INK,"shape":"arc","start":0,"end":180,"width":LW})

    # Center divider
    s.append({"pts":[(cx,cy-int(H*0.30)),(cx,cy+int(H*0.30))],"color":ACC,"width":max(1,LW-1),"shape":"line"})

    # Hemisphere outlines on top
    s.append({"pts":[(cx-int(W*0.38),cy-int(H*0.30)),(cx+int(W*0.04),cy+int(H*0.30))],
              "color":INK,"fill":None,"width":LW,"shape":"ellipse"})
    s.append({"pts":[(cx-int(W*0.04),cy-int(H*0.30)),(cx+int(W*0.38),cy+int(H*0.30))],
              "color":INK,"fill":None,"width":LW,"shape":"ellipse"})

    # Spark nodes
    for nx_,ny_,nr in [(cx-int(W*0.20),cy-int(H*0.25),8),(cx+int(W*0.20),cy-int(H*0.25),8),
                        (cx-int(W*0.28),cy+int(H*0.05),6),(cx+int(W*0.28),cy+int(H*0.05),6)]:
        s.append({"pts":[(nx_-nr,ny_-nr),(nx_+nr,ny_+nr)],"color":HI,"fill":HI,"shape":"ellipse"})

    bold = get_font(int(H*0.070), bold=True)
    s.append({"pts":[(cx-int(W*0.18),int(H*0.88))],"color":INK,"shape":"text","text":"INTELLIGENCE","font":bold})
    return s


def build_audio_strokes(W, H, col):
    INK, HI, ACC, FILL = col["ink"], col["hi"], col["acc"], col["fill"]
    s  = []
    LW = lw(H)
    cx = W//2

    # Mic body
    s.append({"pts":[(cx-int(W*0.09),int(H*0.07)),(cx+int(W*0.09),int(H*0.07)+int(H*0.30))],
              "color":INK,"fill":FILL,"width":LW+1,"shape":"rect","radius":int(W*0.09)})
    # Mic grille lines
    for gi in range(3):
        gy = int(H*0.12)+gi*int(H*0.07)
        s.append({"pts":[(cx-int(W*0.07),gy),(cx+int(W*0.07),gy)],"color":ACC,"width":max(1,LW-1),"shape":"line"})
    # Stand arc
    s.append({"pts":[cx-int(W*0.16),int(H*0.30),cx+int(W*0.16),int(H*0.50)],
              "color":INK,"shape":"arc","start":0,"end":180,"width":LW})
    s.append({"pts":[(cx,int(H*0.50)),(cx,int(H*0.58))],"color":INK,"width":LW,"shape":"line"})
    s.append({"pts":[(cx-int(W*0.12),int(H*0.58)),(cx+int(W*0.12),int(H*0.58))],"color":INK,"width":LW,"shape":"line"})

    # Waveform bars
    amps = [0.08,0.15,0.25,0.40,0.55,0.68,0.78,0.85,0.80,0.70,0.56,0.40,0.25,0.15,0.08]
    bw_  = int(W*0.032)
    total_w = len(amps)*(bw_+int(W*0.012))
    sx_  = (W-total_w)//2
    wy   = int(H*0.76)
    for i,amp in enumerate(amps):
        bh_ = int(H*amp*0.40)
        t_  = i/(len(amps)-1)
        rc  = tuple(int(INK[c]*(1-t_)+HI[c]*t_) for c in range(3))
        s.append({"pts":[(sx_,wy-bh_),(sx_+bw_,wy+bh_)],
                  "color":rc,"fill":(*ACC,180),"width":LW,"shape":"rect","radius":bw_//2})
        sx_ += bw_+int(W*0.012)

    bold = get_font(int(H*0.075), bold=True)
    s.append({"pts":[(cx-int(W*0.16),int(H*0.88))],"color":INK,"shape":"text","text":"AUDIO WAVE","font":bold})
    return s


def build_shield_strokes(W, H, col):
    INK, HI, ACC, FILL = col["ink"], col["hi"], col["acc"], col["fill"]
    s  = []
    LW = lw(H)
    cx = W//2

    # Shield fill
    shield = [(cx,int(H*0.06)),(cx+int(W*0.36),int(H*0.18)),
              (cx+int(W*0.36),int(H*0.55)),(cx,int(H*0.90)),
              (cx-int(W*0.36),int(H*0.55)),(cx-int(W*0.36),int(H*0.18))]
    s.append({"pts":shield,"color":INK,"fill":FILL,"shape":"poly"})

    # Inner shield border
    scale = 0.82
    inner = [(cx+(p[0]-cx)*scale, cx+(p[1]-cx)*scale) if False
             else (cx+(p[0]-cx)*scale, int(H*0.06)+(p[1]-int(H*0.06))*scale)
             for p in shield]
    s.append({"pts":inner,"color":ACC,"fill":None,"shape":"poly"})

    # Lock body
    lbx,lby = cx-int(W*0.13),int(H*0.46)
    lbw,lbh = int(W*0.26),int(H*0.23)
    s.append({"pts":[(lbx,lby),(lbx+lbw,lby+lbh)],
              "color":INK,"fill":HI,"width":LW,"shape":"rect","radius":int(H*0.025)})

    # Shackle
    s.append({"pts":[cx-int(W*0.10),int(H*0.34),cx+int(W*0.10),int(H*0.52)],
              "color":INK,"shape":"arc","start":180,"end":360,"width":LW+1})

    # Keyhole
    kx,ky = cx,lby+int(lbh*0.38)
    s.append({"pts":[(kx-int(W*0.030),ky-int(H*0.028)),(kx+int(W*0.030),ky+int(H*0.028))],
              "color":(255,255,255),"fill":(255,255,255),"shape":"ellipse"})
    s.append({"pts":[(kx-int(W*0.015),ky+int(H*0.012)),(kx+int(W*0.015),ky+int(H*0.060))],
              "color":(255,255,255),"fill":(255,255,255),"shape":"rect"})

    # Check mark over shield
    chk = [(cx-int(W*0.14),int(H*0.28)),(cx-int(W*0.04),int(H*0.40)),(cx+int(W*0.16),int(H*0.18))]
    # skip — lock is enough

    bold = get_font(int(H*0.075), bold=True)
    s.append({"pts":[(cx-int(W*0.14),int(H*0.94))],"color":INK,"shape":"text","text":"SECURITY","font":bold})
    return s


def build_data_strokes(W, H, col):
    INK, HI, ACC, FILL = col["ink"], col["hi"], col["acc"], col["fill"]
    s  = []
    LW = lw(H)
    pad  = int(W*0.10)
    base = int(H*0.80)
    cw   = W-2*pad
    ch   = int(H*0.62)
    bar_w= int(cw/9.5)

    # Grid
    for gi in range(1,6):
        gy = base-int(gi*ch/5)
        s.append({"pts":[(pad,gy),(W-pad,gy)],"color":ACC,"width":1,"shape":"line"})

    # Axes
    s.append({"pts":[(pad,int(H*0.12)),(pad,base)],"color":INK,"width":LW,"shape":"line"})
    s.append({"pts":[(pad,base),(W-pad,base)],"color":INK,"width":LW,"shape":"line"})

    bars    = [0.40,0.65,0.50,0.82,0.58,0.72,0.45]
    bar_cols= [INK,HI,ACC[:3],INK,HI,ACC[:3],INK]
    for i,(h_ratio,bcol) in enumerate(zip(bars,bar_cols)):
        bx  = pad+int((i+0.3)*cw/len(bars))
        bh_ = int(h_ratio*ch)
        s.append({"pts":[(bx,base-bh_),(bx+bar_w,base)],
                  "color":INK,"fill":bcol if isinstance(bcol,tuple) and len(bcol)==3 else FILL,
                  "width":LW,"shape":"rect","radius":int(bar_w*0.18)})
        # Value label on top
        font_s = get_font(int(H*0.038))
        s.append({"pts":[(bx+bar_w//4,base-bh_-int(H*0.055))],
                  "color":INK,"shape":"text","text":f"{int(h_ratio*100)}%","font":font_s})

    # Arrowheads
    s.append({"pts":[(pad,int(H*0.10)),(pad-7,int(H*0.15)),(pad+7,int(H*0.15))],"color":INK,"fill":INK,"shape":"poly"})
    s.append({"pts":[(W-pad+4,base),(W-pad-9,base-6),(W-pad-9,base+6)],"color":INK,"fill":INK,"shape":"poly"})

    bold = get_font(int(H*0.070), bold=True)
    s.append({"pts":[(int(W*0.36),int(H*0.03))],"color":INK,"shape":"text","text":"DATA","font":bold})
    return s


def build_network_strokes(W, H, col):
    INK, HI, ACC, FILL = col["ink"], col["hi"], col["acc"], col["fill"]
    s  = []
    LW = lw(H)

    nodes = [(0.50,0.18),(0.18,0.46),(0.82,0.46),(0.33,0.74),(0.67,0.74)]
    edges = [(0,1),(0,2),(1,3),(2,4),(1,2),(3,4),(0,3),(0,4),(1,4)]

    for a,b in edges:
        x1,y1 = int(nodes[a][0]*W),int(nodes[a][1]*H)
        x2,y2 = int(nodes[b][0]*W),int(nodes[b][1]*H)
        s.append({"pts":[(x1,y1),(x2,y2)],"color":ACC,"width":max(1,LW-1),"shape":"line"})

    hr = int(H*0.048)
    br = int(H*0.060)
    for i,(nx_,ny_) in enumerate(nodes):
        x_,y_ = int(nx_*W),int(ny_*H)
        hcol  = HI if i==0 else INK
        # Head
        s.append({"pts":[(x_-hr,y_-int(H*0.14)-hr),(x_+hr,y_-int(H*0.14)+hr)],
                  "color":hcol,"fill":FILL,"width":LW,"shape":"ellipse"})
        # Body arc
        s.append({"pts":[x_-br,y_-int(H*0.06),x_+br,y_+int(H*0.08)],
                  "color":hcol,"shape":"arc","start":180,"end":360,"width":LW})

    # Signal dots on edges
    for a,b in edges[:4]:
        x1,y1 = int(nodes[a][0]*W),int(nodes[a][1]*H)
        x2,y2 = int(nodes[b][0]*W),int(nodes[b][1]*H)
        mx_,my_ = (x1+x2)//2,(y1+y2)//2
        s.append({"pts":[(mx_-5,my_-5),(mx_+5,my_+5)],"color":HI,"fill":HI,"shape":"ellipse"})

    bold = get_font(int(H*0.070), bold=True)
    s.append({"pts":[(int(W*0.34),int(H*0.88))],"color":INK,"shape":"text","text":"NETWORK","font":bold})
    return s


def build_globe_strokes(W, H, col):
    INK, HI, ACC, FILL = col["ink"], col["hi"], col["acc"], col["fill"]
    s  = []
    LW = lw(H)
    cx,cy = W//2, int(H*0.44)
    r = int(H*0.32)

    # Globe fill
    s.append({"pts":[(cx-r,cy-r),(cx+r,cy+r)],"color":INK,"fill":FILL,"width":LW,"shape":"ellipse"})

    # Ocean fill
    s.append({"pts":[(cx-r+LW,cy-r+LW),(cx+r-LW,cy+r-LW)],
              "color":HI,"fill":(*ACC,180),"width":1,"shape":"ellipse"})

    # Latitude lines
    for lat in [-0.65,-0.38,0,0.38,0.65]:
        ry2 = int(r*math.sqrt(max(0,1-lat**2)))
        ly  = cy+int(r*lat)
        s.append({"pts":[cx-ry2,ly-int(ry2*0.22),cx+ry2,ly+int(ry2*0.22)],
                  "color":INK,"shape":"arc","start":0,"end":360,"width":max(1,LW-1)})

    # Longitude lines
    for i in range(5):
        ang = i*36
        rx2 = int(r*abs(math.cos(math.radians(ang))))
        if rx2 > 10:
            s.append({"pts":[cx-rx2,cy-r,cx+rx2,cy+r],
                      "color":INK,"shape":"arc","start":0,"end":360,"width":max(1,LW-1)})

    # Outer ring
    s.append({"pts":[(cx-r,cy-r),(cx+r,cy+r)],"color":INK,"fill":None,"width":LW+1,"shape":"ellipse"})

    # Stand
    s.append({"pts":[(cx,cy+r),(cx,int(H*0.82))],"color":INK,"width":LW,"shape":"line"})
    s.append({"pts":[(cx-int(W*0.14),int(H*0.82)),(cx+int(W*0.14),int(H*0.82))],"color":INK,"width":LW+1,"shape":"line"})

    # Location pin
    px_,py_ = cx+int(r*0.35),cy-int(r*0.45)
    s.append({"pts":[(px_-8,py_-14),(px_+8,py_+2)],"color":(220,40,40),"fill":(220,40,40),"shape":"ellipse"})
    s.append({"pts":[(px_,py_+2),(px_,py_+16)],"color":(220,40,40),"width":LW,"shape":"line"})

    bold = get_font(int(H*0.070), bold=True)
    s.append({"pts":[(cx-int(W*0.12),int(H*0.88))],"color":INK,"shape":"text","text":"GLOBAL","font":bold})
    return s


def build_checklist_strokes(W, H, col):
    INK, HI, ACC, FILL = col["ink"], col["hi"], col["acc"], col["fill"]
    s    = []
    LW   = lw(H)
    font = get_font(int(H*0.052))
    bold = get_font(int(H*0.072), bold=True)
    items= ["Plan your goals","Take action","Track progress","Celebrate wins"]
    box_s= int(H*0.080)

    # Header
    s.append({"pts":[(int(W*0.12),int(H*0.04))],"color":INK,"shape":"text","text":"✅ TO-DO LIST","font":bold})
    # Divider line
    s.append({"pts":[(int(W*0.10),int(H*0.12)),(int(W*0.90),int(H*0.12))],"color":ACC,"width":LW,"shape":"line"})

    for i,item in enumerate(items):
        y_  = int(H*(0.18+i*0.18))
        bx_ = int(W*0.10)
        done= i < 2
        col_= HI if done else INK

        # Checkbox
        s.append({"pts":[(bx_,y_),(bx_+box_s,y_+box_s)],
                  "color":col_,"fill":(*FILL,180) if not done else (*ACC,200),
                  "width":LW,"shape":"rect","radius":int(box_s*0.22)})

        if done:
            # Checkmark
            s.append({"pts":[(bx_+int(box_s*0.15),y_+int(box_s*0.52)),
                              (bx_+int(box_s*0.42),y_+int(box_s*0.80)),
                              (bx_+int(box_s*0.85),y_+int(box_s*0.15))],
                      "color":HI,"width":LW+1,"shape":"line"})

        # Text
        txt_col = (150,150,150) if done else INK
        s.append({"pts":[(bx_+box_s+int(W*0.04),y_+int(box_s*0.14))],
                  "color":txt_col,"shape":"text","text":item,"font":font})

        # Strikethrough for done items
        if done:
            tw_ = len(item)*int(H*0.028)
            s.append({"pts":[(bx_+box_s+int(W*0.04),y_+int(box_s*0.52)),
                              (bx_+box_s+int(W*0.04)+tw_,y_+int(box_s*0.52))],
                      "color":ACC,"width":max(1,LW-1),"shape":"line"})
    return s


# Dispatch table
STROKE_BUILDERS = {
    "neural_network": build_neural_network_strokes,
    "growth":         build_growth_chart_strokes,
    "idea":           build_lightbulb_strokes,
    "future":         build_rocket_strokes,
    "code":           build_code_strokes,
    "intelligence":   build_brain_strokes,
    "audio":          build_audio_strokes,
    "security":       build_shield_strokes,
    "data":           build_data_strokes,
    "network":        build_network_strokes,
    "globe":          build_globe_strokes,
    "productivity":   build_checklist_strokes,
}


TOPIC_MAP = {
    "chatgpt":"neural_network","gpt":"neural_network","openai":"neural_network",
    "claude":"neural_network","anthropic":"neural_network",
    "ai":"intelligence","intelligence":"intelligence","brain":"intelligence","robot":"intelligence",
    "github":"code","code":"code","developer":"code","coding":"code","programming":"code",
    "algorithm":"code","copilot":"code",
    "elevenlabs":"audio","voice":"audio","audio":"audio","podcast":"audio","sound":"audio","music":"audio",
    "video":"future","film":"future","runway":"future","camera":"future","sora":"future","cinematic":"future",
    "money":"growth","business":"growth","revenue":"growth","sales":"growth",
    "marketing":"growth","startup":"growth","profit":"growth","growth":"growth",
    "idea":"idea","creative":"idea","innovation":"idea","think":"idea","lightbulb":"idea",
    "future":"future","technology":"future","revolution":"future","rocket":"future","space":"future",
    "people":"network","social":"network","community":"network","team":"network","connect":"network",
    "notion":"productivity","productivity":"productivity","organize":"productivity","task":"productivity",
    "global":"globe","world":"globe","international":"globe","country":"globe","map":"globe",
    "search":"intelligence","perplexity":"intelligence","google":"data","find":"intelligence",
    "data":"data","analytics":"data","chart":"data","stats":"data","metrics":"data",
    "security":"security","privacy":"security","safe":"security","protect":"security","hack":"security",
}


def detect_topic(words, heading):
    for word in heading.lower().split():
        k = word.strip(".,!?")
        if k in TOPIC_MAP:
            return TOPIC_MAP[k]
    for w in words:
        k = w["text"].lower().strip(".,!?")
        if k in TOPIC_MAP:
            return TOPIC_MAP[k]
    return "idea"


# ─────────────────────────────────────────────────────────────
# WHITEBOARD BASE
# ─────────────────────────────────────────────────────────────

def make_whiteboard_base(W, H):
    img  = Image.new("RGB",(W,H),WB_BG)
    draw = ImageDraw.Draw(img)
    # Horizontal ruled lines
    for y in range(0,H,int(H*0.055)):
        draw.line([(0,y),(W,y)],fill=WB_LINE,width=1)
    # Subtle margin line left
    draw.line([(int(W*0.06),0),(int(W*0.06),H)],fill=(220,180,180),width=2)
    # Paper shadow at top
    draw.rectangle([0,0,W,int(H*0.008)],fill=WB_SHADOW)
    return img


# ─────────────────────────────────────────────────────────────
# HAND / ERASER OVERLAY
# ─────────────────────────────────────────────────────────────

_hand_cache   = {}
_eraser_cache = {}

def load_hand(W):
    if W not in _hand_cache:
        if os.path.exists(HAND_PNG_PATH):
            img = Image.open(HAND_PNG_PATH).convert("RGBA")
            hw  = int(W*0.26)
            _hand_cache[W] = img.resize((hw,int(img.height*hw/img.width)),Image.LANCZOS)
        else:
            _hand_cache[W] = None
    return _hand_cache[W]

def load_eraser(W):
    if W not in _eraser_cache:
        if os.path.exists(ERASER_PNG_PATH):
            img = Image.open(ERASER_PNG_PATH).convert("RGBA")
            hw  = int(W*0.18)
            _eraser_cache[W] = img.resize((hw,int(img.height*hw/img.width)),Image.LANCZOS)
        else:
            # Synthesise a simple eraser rectangle if no PNG
            hw,hh = int(W*0.16),int(W*0.08)
            img   = Image.new("RGBA",(hw,hh),(245,220,180,220))
            d     = ImageDraw.Draw(img)
            d.rectangle([0,0,hw-1,hh-1],outline=(160,130,90,255),width=3)
            _eraser_cache[W] = img
    return _eraser_cache[W]


def paste_tool(base_img, tool_img, tip_x, tip_y, tip_frac_x=0.15, tip_frac_y=0.85):
    """Paste hand/eraser so that its tip lands at (tip_x, tip_y)."""
    if tool_img is None:
        return base_img
    ox = int(tip_x - tool_img.width  * tip_frac_x)
    oy = int(tip_y - tool_img.height * tip_frac_y)
    result = base_img.convert("RGBA")
    result.paste(tool_img, (ox,oy), tool_img)
    return result.convert("RGB")


# ─────────────────────────────────────────────────────────────
# ERASE TRANSITION
# Eraser sweeps left→right over the canvas, wiping to white
# ─────────────────────────────────────────────────────────────

def erase_frame(prev_illus_rgb, W, H, progress):
    """
    progress 0→1: eraser moves left→right wiping the canvas clean.
    Returns (frame_rgb, eraser_tip_x, eraser_tip_y)
    """
    # Smooth easing
    p   = progress*progress*(3-2*progress)
    ex  = int(p * W)
    ey  = H//2 + int(math.sin(p * math.pi * 3) * H * 0.06)

    base   = make_whiteboard_base(W, H)
    result = Image.new("RGBA",(W,H))

    # Left of eraser → whiteboard base (erased)
    left_part  = base.crop((0,0,ex,H)).convert("RGBA")
    result.paste(left_part,(0,0))

    # Right of eraser → previous illustration still visible
    right_part = Image.fromarray(prev_illus_rgb).crop((ex,0,W,H)).convert("RGBA")
    result.paste(right_part,(ex,0))

    # Eraser smear line (slightly off-white messy stroke)
    draw = ImageDraw.Draw(result,"RGBA")
    smear_w = int(W*0.055)
    for dy_ in range(-smear_w//2, smear_w//2, 3):
        alpha = int(120*(1-abs(dy_)/(smear_w//2)))
        draw.line([(max(0,ex-smear_w),ey+dy_),(ex,ey+dy_)],
                  fill=(255,253,248,alpha),width=2)

    return result.convert("RGB"), ex, ey


# ─────────────────────────────────────────────────────────────
# HEADING OVERLAY  (top narration — no subtitles)
# ─────────────────────────────────────────────────────────────

def draw_heading(img, scene, t, W, H):
    alpha = min(255, int(255 * t / 0.6)) if t < 0.6 else 255
    if alpha == 0:
        return img

    draw     = ImageDraw.Draw(img,"RGBA")
    heading  = scene.get("heading","").upper()
    narration= scene.get("narration","")
    bold     = get_font(int(H*0.048), bold=True)
    font_sm  = get_font(int(H*0.024))

    # Top banner
    banner_h = int(H*0.095)
    draw.rectangle([0,0,W,banner_h],fill=(15,15,20,int(210*alpha/255)))
    # Accent left strip
    topic  = detect_topic([], heading)
    col    = C(topic)
    draw.rectangle([0,0,int(W*0.008),banner_h],fill=(*col["hi"],alpha))

    # Heading text
    bb   = draw.textbbox((0,0),heading,font=bold)
    tx   = int(W*0.025)
    ty   = (banner_h-(bb[3]-bb[1]))//2
    # Shadow
    draw.text((tx+2,ty+2),heading,font=bold,fill=(0,0,0,int(150*alpha/255)))
    draw.text((tx,ty),heading,font=bold,fill=(255,255,255,alpha))

    # Narration strip at bottom
    narr_alpha = min(255,int(255*(t-0.4)/0.5)) if t>0.4 else 0
    if narr_alpha>0:
        nlines = textwrap.fill(narration, width=max(10,int(W*0.065))).split("\n")[:2]
        nb_h   = len(nlines)*int(H*0.032)+int(H*0.018)
        ny_    = H - nb_h - int(H*0.012)
        draw.rounded_rectangle([int(W*0.02),ny_-int(H*0.008),
                                 int(W*0.98),ny_+nb_h],
                                radius=int(H*0.012),
                                fill=(15,15,20,int(185*narr_alpha/255)))
        draw.rectangle([int(W*0.02),ny_-int(H*0.008),
                        int(W*0.02)+int(W*0.006),ny_+nb_h],
                       fill=(*col["hi"],narr_alpha))
        for ni,nline in enumerate(nlines):
            draw.text((int(W*0.035),ny_+int(H*0.010)+ni*int(H*0.032)),
                      nline,font=font_sm,fill=(230,230,220,narr_alpha))
    return img


# ─────────────────────────────────────────────────────────────
# ASSEMBLYAI
# ─────────────────────────────────────────────────────────────

def transcribe_with_timestamps(audio_path, api_key):
    headers = {"authorization": api_key}
    print("      Uploading to AssemblyAI...")
    try:
        with open(audio_path,"rb") as f:
            up = requests.post("https://api.assemblyai.com/v2/upload",
                               headers=headers,data=f,timeout=60)
        up.raise_for_status()
        upload_data = up.json()
    except requests.RequestException as e:
        print(f"      Upload failed: {e}"); return []
    if "upload_url" not in upload_data:
        print(f"      Error: {upload_data}"); return []
    try:
        tr = requests.post("https://api.assemblyai.com/v2/transcript",
                           headers=headers,
                           json={"audio_url":upload_data["upload_url"]},timeout=30)
        tr.raise_for_status()
        tr_data = tr.json()
    except requests.RequestException as e:
        print(f"      Error: {e}"); return []
    if "id" not in tr_data:
        print(f"      Error: {tr_data.get('error',tr_data)}"); return []
    tid = tr_data["id"]
    print(f"      Transcribing (id={tid})...")
    while True:
        try:
            poll = requests.get(f"https://api.assemblyai.com/v2/transcript/{tid}",
                                headers=headers,timeout=30).json()
        except Exception:
            time.sleep(3); continue
        status = poll.get("status")
        if status=="completed":
            return [{"text":w["text"].lower().strip(".,!?"),
                     "start":w["start"]/1000,"end":w["end"]/1000}
                    for w in (poll.get("words") or [])]
        elif status=="error":
            print(f"      Error: {poll.get('error')}"); return []
        time.sleep(2)


def text_fallback_words(narration, duration):
    wl  = narration.split()
    tpw = duration/max(1,len(wl))
    return [{"text":w.lower().strip(".,!?"),"start":j*tpw,"end":(j+1)*tpw}
            for j,w in enumerate(wl)]


# ─────────────────────────────────────────────────────────────
# MAIN VIDEO AGENT
# ─────────────────────────────────────────────────────────────

DRAW_IN_FRAC  = 0.62   # fraction of clip spent drawing in
ERASE_FRAC    = 0.18   # fraction of clip spent erasing (at end)
HOLD_FRAC     = 0.20   # fraction of clip held fully drawn


class VideoAgent:
    def __init__(self):
        global WIDTH, HEIGHT
        fmt    = ask_format()
        WIDTH  = fmt["width"]
        HEIGHT = fmt["height"]
        print(f"\n   Format: {fmt['label']} ({WIDTH}x{HEIGHT})")
        self.assemblyai_key = os.environ.get("ASSEMBLYAI_API_KEY")
        if not self.assemblyai_key:
            print("   ASSEMBLYAI_API_KEY not set — text-split fallback.")
        self.hand   = load_hand(WIDTH)
        self.eraser = load_eraser(WIDTH)
        print(f"   Hand:   {'loaded' if self.hand   else 'not found (running without)'}")
        print(f"   Eraser: {'loaded' if self.eraser else 'synthesised rectangle'}")

    def compose(self, scenes, audio_files, output_path="output/final_video.mp4"):
        os.makedirs("output", exist_ok=True)
        clips = []
        total = len(scenes)

        # Pre-build strokes for every scene
        print("\n   Building stroke illustrations...")
        all_strokes = []
        all_topics  = []
        for i,scene in enumerate(scenes):
            topic   = detect_topic([], scene.get("heading",""))
            builder = STROKE_BUILDERS.get(topic, build_lightbulb_strokes)
            strokes = builder(WIDTH, HEIGHT, C(topic))
            all_strokes.append(strokes)
            all_topics.append(topic)
            print(f"      Scene {i+1}: {topic}  ({len(strokes)} strokes)")

        for i,(scene,audio_path) in enumerate(zip(scenes,audio_files)):
            sn      = i+1
            topic   = all_topics[i]
            strokes = all_strokes[i]
            col     = C(topic)
            print(f"\n   Scene {sn}/{total}: {scene.get('heading','')}")

            audio_clip = AudioFileClip(audio_path)
            duration   = audio_clip.duration + 0.5

            words = []
            if self.assemblyai_key:
                words = transcribe_with_timestamps(audio_path, self.assemblyai_key)
                if words: print(f"      {len(words)} words synced")
            if not words:
                words = text_fallback_words(scene.get("narration",""), duration)
                print(f"      Text-split fallback: {len(words)} words")

            print("      Rendering hand-drawing frames...")

            draw_dur  = duration * DRAW_IN_FRAC
            hold_dur  = duration * HOLD_FRAC
            erase_dur = duration * ERASE_FRAC

            hand_ref   = self.hand
            eraser_ref = self.eraser
            sc         = scene
            st         = strokes
            W_,H_      = WIDTH, HEIGHT

            def make_frame(t,
                           _sc=sc, _st=st, _w=words,
                           _dd=draw_dur, _hd=hold_dur, _ed=erase_dur,
                           _dur=duration, _col=col,
                           _hand=hand_ref, _eraser=eraser_ref):

                base = make_whiteboard_base(W_,H_)

                # ── Phase 1: Drawing in ──────────────────────────────
                if t < _dd:
                    prog    = t/_dd
                    prog    = prog*prog*(3-2*prog)  # smoothstep
                    illus   = render_strokes(_st, W_, H_, progress=prog)
                    base.paste(illus,(0,0),illus)

                    # Hand follows tip
                    tx_,ty_ = tip_position(_st, prog)
                    base = paste_tool(base, _hand, tx_, ty_, 0.15, 0.85)

                # ── Phase 2: Hold fully drawn ────────────────────────
                elif t < _dd+_hd:
                    illus = render_strokes(_st, W_, H_, progress=1.0)
                    base.paste(illus,(0,0),illus)
                    # Hand parked off-screen bottom-right
                    base = paste_tool(base, _hand, W_+50, H_+50, 0.15, 0.85)

                # ── Phase 3: Erasing out ─────────────────────────────
                else:
                    ep     = min(1.0,(t-_dd-_hd)/_ed)
                    ep     = ep*ep*(3-2*ep)  # smoothstep easing

                    # Get fully drawn snapshot for erase to work from
                    full_illus = render_strokes(_st, W_, H_, progress=1.0)
                    full_base  = make_whiteboard_base(W_,H_)
                    full_base.paste(full_illus,(0,0),full_illus)
                    full_arr   = np.array(full_base)

                    base_arr,ex,ey = erase_frame(full_arr, W_, H_, ep)
                    base           = Image.fromarray(base_arr)
                    base           = paste_tool(base, _eraser, ex, ey, 0.5, 0.5)

                base = draw_heading(base, _sc, t, W_, H_)
                return np.array(base)

            vc = VideoClip(make_frame, duration=duration)
            if MOVIEPY_V2:
                vc = vc.with_fps(FPS).with_audio(audio_clip)
                from moviepy.video.fx import FadeIn, FadeOut
                vc = vc.with_effects([FadeIn(0.3), FadeOut(0.3)])
            else:
                vc = vc.set_fps(FPS).set_audio(audio_clip)
                vc = fadein(vc,0.3)
                vc = fadeout(vc,0.3)
            clips.append(vc)

        print("\n   Composing final video...")
        final = concatenate_videoclips(clips, method="compose")
        final.write_videofile(output_path, fps=FPS, codec="libx264",
                              audio_codec="aac", audio=True, logger=None)
        for clip in clips: clip.close()
        final.close()
        print(f"\n✅ Video saved: {output_path}")