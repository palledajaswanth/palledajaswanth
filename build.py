"""Builds assets/profile.svg from config.json and photo.jpg.  Run: python build.py"""
import json, os, urllib.request
from html import escape
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

C = json.load(open("config.json", encoding="utf-8"))
filled = lambda v: bool(v) and not v.startswith("[")
photo = ImageOps.exif_transpose(Image.open("photo.jpg")).convert("RGB")
W, H = photo.size

def ascii_art(cols=104, rows=74):
    img = photo.crop((int(W*.08), int(H*.05), int(W*.92), H))
    # background = near-white area connected to the top and upper sides
    m = img.point(lambda p: 255 if p > 228 else 0).split()
    bg = Image.new("L", img.size, 0)
    bg.putdata([255 if a and b and c else 0 for a, b, c in zip(*(x.getdata() for x in m))])
    w, h = img.size
    for xy in [(0,0), (w-1,0), (w//2,0), (0,h//2), (w-1,h//2)]:
        if bg.getpixel(xy) == 255: ImageDraw.floodfill(bg, xy, 128)
    g = ImageEnhance.Contrast(img.convert("L")).enhance(1.25).filter(ImageFilter.UnsharpMask(8, 180))
    bg = bg.point(lambda p: 255 if p == 128 else 0).filter(ImageFilter.MaxFilter(13))  # trim the white halo
    g.paste(0, mask=bg)
    g = g.resize((cols, rows)); bg = bg.resize((cols, rows))
    ramp = ".:-=+*#%@"
    return ["".join(" " if bg.getpixel((x,y)) > 110 else
            ramp[min(8, int((g.getpixel((x,y))/255) ** 1.3 * 9))] for x in range(cols)) for y in range(rows)]

def contributions():
    token, user = os.getenv("GITHUB_TOKEN"), C["username"]
    if not (token and filled(user)): return None
    q = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionLevel weekday}}}}}}"
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": user}}).encode(),
        {"Authorization": "bearer " + token})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]

def text(x, y, s, fill="#fff", size=9, extra=""):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" {extra}>{escape(s)}</text>'

o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 802 668" width="802" height="668" font-family="Courier New,Courier,monospace" font-weight="bold">',
 '<defs><linearGradient id="edge" x2="1" y2="1"><stop stop-color="#7c3aed"/><stop offset=".45" stop-color="#22d3ee"/><stop offset="1" stop-color="#10b981"/></linearGradient>'
 '<linearGradient id="trail" x2="0" y2="1"><stop stop-color="#22d3ee" stop-opacity="0"/><stop offset="1" stop-color="#22d3ee" stop-opacity=".22"/></linearGradient>'
 '<clipPath id="card"><rect x="10" y="10" width="782" height="402" rx="11"/></clipPath></defs>',
 '<rect width="802" height="668" rx="8" fill="#0d1117"/>',
 '<rect x="10" y="10" width="782" height="402" rx="11" fill="#060a18" stroke="url(#edge)" stroke-width="1.5"/>']
for i, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
    o.append(f'<circle cx="{24+i*12}" cy="21" r="3.5" fill="{c}"/>')
o.append(text(401, 25, f'{C["prompt"]}@dev ~ % ./profile.sh --live', "#7d8590", 9, 'text-anchor="middle"'))
o.append('<g><circle cx="754" cy="21" r="3" fill="#f87171"/>' + text(761, 24, "SCANNING", "#f87171", 7) +
         '<animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></g>')
for x, y, w, h, label in [(17,50,325,312,"VISUAL.MAP"), (346,40,436,332,"SYSTEM.INFO")]:
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="none" stroke="#164e63"/>')
    o.append(text(x+11, y+9, label, "#22d3ee", 7, 'letter-spacing="2"'))
for i, line in enumerate(ascii_art()):
    if line.strip():
        o.append(text(27, 70+i*3.85, line, "#22d3ee", 4.6, 'textLength="305" lengthAdjust="spacingAndGlyphs" xml:space="preserve"'))

y = 60
def head(title, color):
    global y
    o.append(text(354, y, title, color, 10))
    x = 360 + len(title)*6
    o.append(f'<path d="M{x} {y-3}H750" stroke="#30506a"/>'); y += 15
def row(label, value):
    global y
    o.append(text(354, y, ".", "#64748b") + text(366, y, label + ":", "#22d3ee"))
    start = 370 + (len(label)+1)*5.5
    o.append(text(start, y, "." * int((524-start)/5.4), "#334155"))
    fit = 'textLength="244" lengthAdjust="spacingAndGlyphs"' if len(value) > 45 else ""
    o.append(text(530, y, value, extra=fit)); y += 13

head(f'{C["prompt"]}@dev', "#a855f7")
for l, k in [("Subject","name"),("Role","role"),("Origin","origin"),("Education","education"),("Focus","focus"),("Status","status")]:
    row(l, C[k])
y += 4; head("- Toolchain", "#34d399")
for l, k in [("Core.Lang","languages"),("Core.Frontend","frontend"),("Core.Backend","backend"),("Core.Database","database"),("Core.Tools","tools"),("Core.Other","other")]:
    row(l, C[k])
y += 4; head("- Contact", "#34d399")
for l, k in [("Grid.Mail","email"),("Grid.Portfolio","portfolio"),("Grid.LinkedIn","linkedin"),("Grid.Github","username")]:
    row(l, C[k].replace("https://", "").replace("www.", ""))

cal = contributions()
status = f'{cal["totalContributions"]} contributions in the last year' if cal else "Awaiting first contribution sync"
o.append('<rect x="354" y="392" width="6" height="10" fill="#22d3ee"><animate attributeName="opacity" values="1;0" calcMode="discrete" dur="1s" repeatCount="indefinite"/></rect>')
o.append(text(366, 400, status))

# scanning line with light trail
o.append('<g clip-path="url(#card)"><g><rect x="10" y="-28" width="782" height="28" fill="url(#trail)"/>'
 '<rect x="10" y="-2" width="782" height="5" fill="#22d3ee" opacity=".18"/><rect x="10" y="0" width="782" height="1.2" fill="#a5f3fc" opacity=".65"/>'
 '<animateTransform attributeName="transform" type="translate" from="0 10" to="0 440" dur="5s" repeatCount="indefinite"/></g></g>')

# contribution grid: last 34 weeks
levels = {"NONE":"#ebedf0","FIRST_QUARTILE":"#9be9a8","SECOND_QUARTILE":"#40c463","THIRD_QUARTILE":"#30a14e","FOURTH_QUARTILE":"#216e39"}
if cal:
    cells = [(c, d["weekday"], d["contributionLevel"]) for c, wk in enumerate(cal["weeks"][-34:]) for d in wk["contributionDays"]]
else:
    cells = [(c, r, "NONE") for c in range(34) for r in range(7)]
for c, r, lv in cells:
    x, cy = 39 + c*21.4, 443 + r*21.4
    o.append(f'<rect x="{x:.1f}" y="{cy:.1f}" width="17" height="17" rx="4" fill="{levels[lv]}"/>')
    if lv != "NONE":
        o.append(f'<rect x="{x-3:.1f}" y="{cy-3:.1f}" width="23" height="23" rx="7" fill="none" stroke="{levels[lv]}" stroke-width="2"><animate attributeName="opacity" values=".15;.8;.15" dur="2.4s" begin="{c%5*.3}s" repeatCount="indefinite"/></rect>')
for i, (x, sy) in enumerate([(20,450),(20,512),(20,573),(54,670-18),(780,458),(780,527),(780,588),(747,650)]):
    o.append(f'<circle cx="{x}" cy="{sy}" r="1.8" fill="#8b949e"><animate attributeName="opacity" values=".2;.9;.2" dur="{2+i%3}s" repeatCount="indefinite"/></circle>')

# rocket, nose to the right, flame trailing
o.append('<g><g transform="translate(0 628)">'
 '<path fill="#fb923c" d="M-14 -4L-30 0L-14 4Z"><animate attributeName="d" values="M-14 -4L-30 0L-14 4Z;M-14 -3L-23 0L-14 3Z;M-14 -4L-30 0L-14 4Z" dur=".25s" repeatCount="indefinite"/></path>'
 '<path fill="#2563eb" d="M-8 -7L-18 -20L6 -8ZM-8 7L-18 20L6 8Z"/><path fill="#60a5fa" d="M-14 -9H6Q18 -7 28 0Q18 7 6 9H-14Z"/>'
 '<circle cx="8" r="4" fill="#dbeafe"/></g>'
 '<animateTransform attributeName="transform" type="translate" from="-35 0" to="840 0" dur="7s" repeatCount="indefinite"/></g></svg>')
open("assets/profile.svg", "w", encoding="utf-8").write("".join(o))

# square avatar for GitHub settings (GitHub crops it to a circle)
s = int(W*.86); left = (W-s)//2
photo.crop((left, int(H*.06), left+s, int(H*.06)+s)).save("assets/avatar.jpg", quality=95)

alt = escape(C["name"] + " developer profile")
open("README.md", "w", encoding="utf-8").write(f'<p align="center">\n  <img src="./assets/profile.svg" width="100%" alt="{alt}">\n</p>\n')
