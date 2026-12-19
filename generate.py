"""Builds the Hong Kong Strive demo catalog.

Outputs:
  svg/*.svg            product art (1200x1600, 3:4 like the theme's cards)
  images/*.png         rendered by render.sh (headless Chrome)
  products.csv         Shopify product import file

Run:  python generate.py && sh render.sh
"""
import csv
import os

W, H = 1200, 1600
INK, BONE, SURFACE, LIME, ORANGE = "#0B0B0B", "#EFEEE9", "#E2E1D9", "#D2FF3A", "#FF4A1C"
SAND, SLATE, ICE, PINE = "#CBBF9F", "#3A4147", "#BFD7E0", "#24453A"

IMAGE_BASE = "https://raw.githubusercontent.com/jomari-tiu/hong-kong-strive/catalog-data/images/"

os.makedirs("svg", exist_ok=True)


def svg(name, bg, body, defs=""):
    doc = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <filter id="shadow" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="28"/>
  </filter>
  {defs}
</defs>
<rect width="{W}" height="{H}" fill="{bg}"/>
{body}
</svg>"""
    with open(f"svg/{name}.svg", "w", encoding="utf-8") as f:
        f.write(doc)
    return name


def zoom(inner, scale, cx, cy):
    """Detail shot: scale the art around (cx, cy) and re-centre it."""
    tx, ty = W / 2 - cx * scale, H / 2 - cy * scale
    return f'<g transform="translate({tx} {ty}) scale({scale})">{inner}</g>'


# ---------------------------------------------------------------- boards

def board_path(kind):
    if kind == "directional":
        return ("M 455 330 C 455 150 520 90 600 90 C 680 90 745 150 745 330 "
                "Q 735 820 748 1330 C 748 1440 700 1500 600 1500 C 500 1500 452 1440 452 1330 "
                "Q 465 820 455 330 Z")
    if kind == "swallow":
        return ("M 440 360 C 440 150 515 80 600 80 C 685 80 760 150 760 360 "
                "Q 745 860 735 1300 L 712 1505 L 600 1390 L 488 1505 L 465 1300 "
                "Q 455 860 440 360 Z")
    # twin
    return ("M 450 290 C 450 150 505 100 600 100 C 695 100 750 150 750 290 "
            "Q 738 800 750 1310 C 750 1450 695 1500 600 1500 C 505 1500 450 1450 450 1310 "
            "Q 462 800 450 290 Z")


def inserts():
    dots = []
    for cy in (620, 1000):
        for dy in (-40, 0, 40):
            for dx in (-22, 22):
                dots.append(f'<circle cx="{600 + dx}" cy="{cy + dy}" r="7" fill="{INK}" opacity=".55"/>')
    return "".join(dots)


def board(name, kind, bg, art, base=False):
    path = board_path(kind)
    clip = f'<clipPath id="b"><path d="{path}"/></clipPath>'
    body = f"""
<path d="{path}" transform="translate(26 34)" fill="{INK}" opacity=".28" filter="url(#shadow)"/>
<g clip-path="url(#b)">{art}{'' if base else inserts()}</g>
<path d="{path}" fill="none" stroke="{INK}" stroke-width="6"/>"""
    return svg(name, bg, body, clip)


def stripes(colors, y0=80, h=1440):
    step = h / len(colors)
    return "".join(f'<rect x="400" y="{y0 + i * step}" width="400" height="{step + 1}" fill="{c}"/>'
                   for i, c in enumerate(colors))


def wordmark(color, y=800, size=150, rotate=True, text="STRIVE"):
    t = f'rotate(-90 600 {y})' if rotate else ""
    return (f'<text x="600" y="{y}" transform="{t}" text-anchor="middle" dominant-baseline="central" '
            f'font-family="Arial Black, Impact, sans-serif" font-size="{size}" letter-spacing="12" '
            f'fill="{color}">{text}</text>')


def corduroy_lines(color, gap=26):
    return "".join(f'<rect x="400" y="{y}" width="400" height="{gap / 2}" fill="{color}"/>'
                   for y in range(80, 1520, gap))


def contours(color, n=9):
    out = []
    for i in range(n):
        r = 60 + i * 55
        out.append(f'<ellipse cx="560" cy="520" rx="{r}" ry="{r * 1.4}" fill="none" '
                   f'stroke="{color}" stroke-width="10"/>')
    return "".join(out)


def grid(color, step=60):
    v = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="{color}" stroke-width="4"/>'
                for x in range(400, 820, step))
    h = "".join(f'<line x1="400" y1="{y}" x2="800" y2="{y}" stroke="{color}" stroke-width="4"/>'
                for y in range(80, 1520, step))
    return v + h


def base_art(color, mark):
    return f'<rect x="400" y="0" width="400" height="{H}" fill="{color}"/>' + wordmark(mark, size=170)


# ---------------------------------------------------------------- bindings

def binding(name, bg, frame, strap, accent):
    body = f"""
<ellipse cx="610" cy="1150" rx="380" ry="40" fill="{INK}" opacity=".25" filter="url(#shadow)"/>
<rect x="250" y="1050" width="700" height="70" rx="30" fill="{frame}" stroke="{INK}" stroke-width="6"/>
<circle cx="600" cy="1085" r="95" fill="{accent}" stroke="{INK}" stroke-width="6"/>
<circle cx="600" cy="1085" r="40" fill="{frame}" stroke="{INK}" stroke-width="6"/>
<path d="M 300 1060 L 320 880 Q 560 860 700 930 Q 840 990 930 1055 Z"
      fill="{frame}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>
<path d="M 280 1060 L 320 600 Q 340 500 450 490 Q 560 495 565 590 L 580 1050 Z"
      fill="{frame}" stroke="{INK}" stroke-width="6"/>
<path d="M 330 680 Q 430 660 540 700" fill="none" stroke="{accent}" stroke-width="22"/>
<path d="M 470 900 Q 620 700 800 930" fill="none" stroke="{INK}" stroke-width="92" stroke-linecap="round"/>
<path d="M 470 900 Q 620 700 800 930" fill="none" stroke="{strap}" stroke-width="80" stroke-linecap="round"/>
<path d="M 780 1030 Q 880 940 960 1040" fill="none" stroke="{INK}" stroke-width="62" stroke-linecap="round"/>
<path d="M 780 1030 Q 880 940 960 1040" fill="none" stroke="{strap}" stroke-width="50" stroke-linecap="round"/>
<rect x="760" y="890" width="70" height="40" rx="8" fill="{accent}" stroke="{INK}" stroke-width="5"
      transform="rotate(35 795 910)"/>"""
    return svg(name, bg, body), body


# ---------------------------------------------------------------- apparel

def jacket(name, bg, main, trim):
    body = f"""
<path d="M 520 340 L 400 380 L 190 1000 L 270 1030 L 390 620 L 380 1350 L 820 1350 L 810 620 L 930 1030 L 1010 1000 L 800 380 L 680 340 Z"
      transform="translate(24 30)" fill="{INK}" opacity=".25" filter="url(#shadow)"/>
<path d="M 495 360 Q 470 190 600 170 Q 730 190 705 360 Z" fill="{main}" stroke="{INK}" stroke-width="6"/>
<path d="M 520 340 L 400 380 L 190 1000 L 270 1030 L 390 620 L 380 1350 L 820 1350 L 810 620 L 930 1030 L 1010 1000 L 800 380 L 680 340 Q 600 390 520 340 Z"
      fill="{main}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>
<path d="M 190 1000 L 270 1030 L 282 995 L 203 966 Z" fill="{trim}" stroke="{INK}" stroke-width="5"/>
<path d="M 1010 1000 L 930 1030 L 918 995 L 997 966 Z" fill="{trim}" stroke="{INK}" stroke-width="5"/>
<rect x="380" y="1300" width="440" height="50" fill="{trim}" stroke="{INK}" stroke-width="5"/>
<line x1="600" y1="365" x2="600" y2="1350" stroke="{INK}" stroke-width="8"/>
<line x1="440" y1="900" x2="530" y2="1060" stroke="{INK}" stroke-width="6"/>
<line x1="760" y1="900" x2="670" y2="1060" stroke="{INK}" stroke-width="6"/>
<line x1="650" y1="520" x2="760" y2="520" stroke="{INK}" stroke-width="6"/>
<rect x="470" y="470" width="80" height="34" rx="4" fill="{trim}"/>"""
    return svg(name, bg, body), body


def bib(name, bg, main, trim):
    body = f"""
<path d="M 470 300 L 730 300 L 740 560 L 830 600 L 860 1450 L 680 1450 L 605 820 L 595 820 L 520 1450 L 340 1450 L 370 600 L 460 560 Z"
      transform="translate(24 30)" fill="{INK}" opacity=".25" filter="url(#shadow)"/>
<path d="M 490 300 L 450 120" stroke="{INK}" stroke-width="40" stroke-linecap="round"/>
<path d="M 710 300 L 750 120" stroke="{INK}" stroke-width="40" stroke-linecap="round"/>
<path d="M 490 300 L 450 120" stroke="{trim}" stroke-width="28" stroke-linecap="round"/>
<path d="M 710 300 L 750 120" stroke="{trim}" stroke-width="28" stroke-linecap="round"/>
<path d="M 470 300 L 730 300 L 740 560 L 830 600 L 860 1450 L 680 1450 L 605 820 L 595 820 L 520 1450 L 340 1450 L 370 600 L 460 560 Z"
      fill="{main}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>
<rect x="520" y="360" width="160" height="120" rx="10" fill="none" stroke="{INK}" stroke-width="6"/>
<path d="M 370 1050 L 545 1050 M 655 1050 L 832 1050" stroke="{INK}" stroke-width="6"/>
<path d="M 345 1380 L 525 1380 L 520 1450 L 340 1450 Z" fill="{trim}" stroke="{INK}" stroke-width="5"/>
<path d="M 675 1380 L 855 1380 L 860 1450 L 680 1450 Z" fill="{trim}" stroke="{INK}" stroke-width="5"/>"""
    return svg(name, bg, body), body


def mitts(name, bg, main, cuff):
    one = f"""
<rect x="0" y="0" width="300" height="440" rx="150" fill="{main}" stroke="{INK}" stroke-width="6"/>
<ellipse cx="-20" cy="250" rx="70" ry="120" transform="rotate(-25 -20 250)" fill="{main}" stroke="{INK}" stroke-width="6"/>
<rect x="10" y="380" width="280" height="260" rx="30" fill="{cuff}" stroke="{INK}" stroke-width="6"/>
<path d="M 30 440 L 270 440" stroke="{INK}" stroke-width="5"/>
<rect x="110" y="520" width="80" height="34" rx="4" fill="{INK}"/>"""
    body = f"""
<ellipse cx="600" cy="1260" rx="420" ry="40" fill="{INK}" opacity=".25" filter="url(#shadow)"/>
<g transform="translate(260 520) rotate(-8)">{one}</g>
<g transform="translate(940 560) scale(-1 1) rotate(-8)">{one}</g>"""
    return svg(name, bg, body), body


def beanie(name, bg, main, cuff, pom):
    ribs = "".join(f'<line x1="{x}" y1="980" x2="{x}" y2="1160" stroke="{INK}" stroke-width="5" opacity=".5"/>'
                   for x in range(370, 840, 34))
    body = f"""
<ellipse cx="600" cy="1250" rx="360" ry="40" fill="{INK}" opacity=".25" filter="url(#shadow)"/>
<circle cx="600" cy="420" r="120" fill="{pom}" stroke="{INK}" stroke-width="6"/>
<path d="M 360 1000 Q 340 520 600 500 Q 860 520 840 1000 Z" fill="{main}" stroke="{INK}" stroke-width="6"/>
<rect x="340" y="960" width="520" height="210" rx="20" fill="{cuff}" stroke="{INK}" stroke-width="6"/>
{ribs}
<rect x="540" y="1030" width="120" height="70" rx="6" fill="{INK}"/>
<text x="600" y="1066" text-anchor="middle" dominant-baseline="central" font-family="Arial Black, sans-serif"
      font-size="26" fill="{LIME}">STRV</text>"""
    return svg(name, bg, body), body


def gaiter(name, bg, main, band):
    bands = "".join(f'<rect x="420" y="{y}" width="360" height="40" fill="{band}"/>' for y in (620, 760, 900))
    body = f"""
<ellipse cx="600" cy="1240" rx="300" ry="36" fill="{INK}" opacity=".25" filter="url(#shadow)"/>
<clipPath id="g"><path d="M 420 420 Q 600 470 780 420 L 790 1180 Q 600 1230 410 1180 Z"/></clipPath>
<g clip-path="url(#g)"><rect x="400" y="380" width="400" height="900" fill="{main}"/>{bands}</g>
<path d="M 420 420 Q 600 470 780 420 L 790 1180 Q 600 1230 410 1180 Z" fill="none" stroke="{INK}" stroke-width="6"/>
<ellipse cx="600" cy="420" rx="180" ry="40" fill="none" stroke="{INK}" stroke-width="6"/>"""
    return svg(name, bg, body), body


# ---------------------------------------------------------------- catalog

PRODUCTS = []


def product(**p):
    PRODUCTS.append(p)


# Boards ---------------------------------------------------------------

board("corduroy-cruiser-1", "twin", SURFACE, corduroy_lines(PINE, 30)
      + f'<rect x="400" y="700" width="400" height="200" fill="{LIME}"/>' + wordmark(INK, 800, 64, False, "CRDRY"))
board("corduroy-cruiser-2", "twin", PINE, base_art(LIME, INK), base=True)
product(handle="corduroy-cruiser", title="Corduroy Cruiser", type="Snowboard",
        tags=["Snowboards", "All-mountain", "Strive house"],
        body="<p>Named after the first groomer of the morning. A directional twin that rolls tidy, "
             "carves clean on hardpack and still pops off a side hit when the run gets boring.</p>"
             "<ul><li>Poplar core with carbon stringers</li><li>Hybrid camber</li><li>Sintered base</li></ul>",
        option="Size", values=["150", "154", "157", "160W"], price=529, wide_extra=20,
        sku="STR-CRC", grams=3200, images=["corduroy-cruiser-1", "corduroy-cruiser-2"],
        specs=dict(flex=5, shape="Directional Twin", terrain=["All-mountain", "Park"], level="Intermediate"))

board("kowloon-park-1", "twin", SURFACE, stripes([ORANGE, INK, BONE, LIME, INK, ORANGE, BONE, INK]))
board("kowloon-park-2", "twin", INK, base_art(ORANGE, INK), base=True)
product(handle="kowloon-park", title="Kowloon Park", type="Snowboard",
        tags=["Snowboards", "Park", "Sale"],
        body="<p>Soft, forgiving and built to be dropped on rails all day. True twin, flat-to-rocker profile "
             "and a topsheet that doesn't mind scratches.</p>"
             "<ul><li>Aspen core</li><li>Flat-to-rocker</li><li>Extruded base, easy to repair</li></ul>",
        option="Size", values=["148", "152", "155"], price=449, compare=499,
        sku="STR-KWP", grams=2900, images=["kowloon-park-1", "kowloon-park-2"],
        specs=dict(flex=3, shape="Twin", terrain=["Park"], level="Beginner"))

board("lantau-line-1", "directional", ICE, f'<rect x="400" y="0" width="400" height="{H}" fill="{BONE}"/>' + contours(SLATE))
board("lantau-line-2", "directional", SLATE, base_art(ICE, INK), base=True)
product(handle="lantau-line", title="Lantau Line", type="Snowboard",
        tags=["Snowboards", "Powder", "Backcountry", "New"],
        body="<p>A stiff directional charger for the days you hike past the rope. Long nose, set-back stance "
             "and a tail that holds when it gets steep.</p>"
             "<ul><li>Full-length carbon laminates</li><li>Directional camber</li><li>Sintered 8000 base</li></ul>",
        option="Size", values=["156", "160", "163"], price=649,
        sku="STR-LTL", grams=3400, images=["lantau-line-1", "lantau-line-2"],
        specs=dict(flex=8, shape="Directional", terrain=["Powder", "Backcountry"], level="Advanced"))

board("night-market-1", "twin", SLATE, f'<rect x="400" y="0" width="400" height="{H}" fill="{INK}"/>' + grid(ORANGE)
      + f'<circle cx="600" cy="800" r="150" fill="{LIME}"/>')
board("night-market-2", "twin", ORANGE, base_art(INK, LIME), base=True)
product(handle="night-market", title="Night Market", type="Snowboard",
        tags=["Snowboards", "Park", "All-mountain", "New"],
        body="<p>Lights on, crowds gone. A mid-soft twin for laps under the floodlights, equally happy in "
             "the park or cruising back to the lift.</p>"
             "<ul><li>Poplar core</li><li>Hybrid rocker</li><li>Glow-in-the-dark sidewalls</li></ul>",
        option="Size", values=["147", "151", "154"], price=489, sold_out=["147"],
        sku="STR-NMK", grams=3000, images=["night-market-1", "night-market-2"],
        specs=dict(flex=4, shape="Twin", terrain=["Park", "All-mountain"], level="Intermediate"))

board("typhoon-split-1", "swallow", BONE, f'<rect x="400" y="0" width="400" height="{H}" fill="{ICE}"/>'
      + "".join(f'<path d="M 380 {y} Q 600 {y - 120} 820 {y}" fill="none" stroke="{INK}" stroke-width="14"/>'
                for y in range(260, 1560, 110)))
board("typhoon-split-2", "swallow", ICE, base_art(INK, ICE), base=True)
product(handle="typhoon-split", title="Typhoon Split", type="Snowboard",
        tags=["Snowboards", "Powder"],
        body="<p>A swallowtail that floats without you leaning back. Wide nose, pin-sharp tail, "
             "made for storm days and nothing else.</p>"
             "<ul><li>Paulownia core</li><li>Rocker nose, camber tail</li><li>Swallowtail</li></ul>",
        option="Size", values=["152", "158"], price=699,
        sku="STR-TYS", grams=3300, images=["typhoon-split-1", "typhoon-split-2"],
        specs=dict(flex=7, shape="Directional", terrain=["Powder"], level="Advanced"))

board("first-chair-1", "twin", LIME, stripes([BONE, BONE, LIME, BONE, BONE], 80) + wordmark(INK, 800, 120, True, "FIRST"))
board("first-chair-2", "twin", BONE, base_art(LIME, INK), base=True)
product(handle="first-chair", title="First Chair", type="Snowboard",
        tags=["Snowboards", "All-mountain", "Beginner"],
        body="<p>Your first board shouldn't fight you. Catch-free rocker, a soft flex and a price that leaves "
             "room for a lesson.</p>"
             "<ul><li>Wood core</li><li>Full rocker</li><li>Extruded base</li></ul>",
        option="Size", values=["140", "145", "150", "155"], price=379,
        sku="STR-FCH", grams=2800, images=["first-chair-1", "first-chair-2"],
        specs=dict(flex=2, shape="Directional Twin", terrain=["All-mountain"], level="Beginner"))


# Bindings -------------------------------------------------------------

def binding_product(handle, title, colors, price, flex_word, body, tags, sku, compare=None):
    images, color_images = [], {}
    for cname, (bg, frame, strap, accent) in colors.items():
        n = f"{handle}-{cname.lower()}"
        _, art = binding(n, bg, frame, strap, accent)
        images.append(n)
        color_images[cname] = n
    first = list(colors.values())[0]
    _, art = binding("tmp", first[0], *first[1:])
    images.append(svg(f"{handle}-detail", first[0], zoom(art, 1.9, 620, 860)))
    os.remove("svg/tmp.svg")
    product(handle=handle, title=title, type="Bindings", tags=["Bindings"] + tags, body=body,
            option="Size", values=["S", "M", "L"], option2="Color", values2=list(colors),
            color_images=color_images, price=price, compare=compare, sku=sku, grams=1800, images=images)


binding_product("anchor-binding", "Anchor Binding",
                {"Ink": (SURFACE, INK, SLATE, LIME), "Bone": (SLATE, BONE, SAND, ORANGE)},
                259, "medium",
                "<p>The everyday binding. Medium flex, tool-free forward lean and ankle straps that don't "
                "cut off circulation by the third run.</p>",
                ["All-mountain"], "STR-ANC")
binding_product("tram-binding", "Tram Binding",
                {"Lime": (INK, LIME, INK, ORANGE), "Ink": (LIME, INK, SLATE, BONE)},
                219, "soft",
                "<p>Soft and surfy for park laps and butters. Low-back highback, cushy baseplate, "
                "quick ratchets.</p>",
                ["Park", "Sale"], "STR-TRM", compare=249)
binding_product("ridge-binding", "Ridge Binding",
                {"Slate": (ICE, SLATE, INK, LIME)},
                319, "stiff",
                "<p>Stiff aluminium baseplate and a carbon-blend highback for edge-to-edge response at speed.</p>",
                ["Powder", "Backcountry", "New"], "STR-RDG")

# Outerwear ------------------------------------------------------------

def apparel_product(handle, title, maker, colors, sizes, price, body, tags, sku, grams, ptype, detail, compare=None):
    images, color_images = [], {}
    first_art = None
    for cname, args in colors.items():
        n = f"{handle}-{cname.lower()}"
        _, art = maker(n, *args)
        first_art = first_art or (args[0], art)
        images.append(n)
        color_images[cname] = n
    images.append(svg(f"{handle}-detail", first_art[0], zoom(first_art[1], *detail)))
    p = dict(handle=handle, title=title, type=ptype, tags=tags, body=body, price=price, compare=compare,
             sku=sku, grams=grams, images=images)
    if sizes:
        p.update(option="Size", values=sizes)
        if len(colors) > 1:
            p.update(option2="Color", values2=list(colors), color_images=color_images)
    elif len(colors) > 1:
        p.update(option="Color", values=list(colors), color_images_opt1=color_images)
    product(**p)


apparel_product("whiteout-shell-jacket", "Whiteout Shell Jacket", jacket,
                {"Ink": (SURFACE, INK, LIME), "Lime": (INK, LIME, INK), "Sand": (SLATE, SAND, ORANGE)},
                ["XS", "S", "M", "L", "XL"], 389,
                "<p>Three-layer shell, 20K waterproofing and pit zips you can find with gloves on. "
                "Cut long enough to cover a bib, roomy enough for a puffy underneath.</p>",
                ["Outerwear", "Jackets", "New"], "STR-WSJ", 900, "Outerwear", (1.9, 600, 520))
apparel_product("groomer-bib", "Groomer Bib", bib,
                {"Ink": (SURFACE, INK, ORANGE), "Pine": (BONE, PINE, LIME)},
                ["S", "M", "L", "XL"], 299,
                "<p>A bib that stays put when you sit in the snow strapping in. Reinforced cuffs, "
                "a chest pocket for your pass, and adjustable braces.</p>",
                ["Outerwear", "Pants", "Sale"], "STR-GRB", 1100, "Outerwear", (1.8, 600, 450), compare=349)
apparel_product("lift-line-mitts", "Lift Line Mitts", mitts,
                {"Ink": (SURFACE, INK, ORANGE)},
                ["S", "M", "L"], 69,
                "<p>Insulated leather-palm mitts with a long gauntlet cuff. Warm enough for a slow chair "
                "on a windy day.</p>",
                ["Accessories", "Gloves"], "STR-LLM", 300, "Accessories", (1.7, 420, 760))
apparel_product("corduroy-beanie", "Corduroy Beanie", beanie,
                {"Lime": (INK, LIME, INK, BONE), "Orange": (SURFACE, ORANGE, INK, ORANGE),
                 "Bone": (PINE, BONE, SAND, LIME)},
                None, 35,
                "<p>Ribbed merino blend with a deep cuff. Fits under a helmet, looks right without one.</p>",
                ["Accessories", "Headwear"], "STR-CBN", 120, "Accessories", (1.8, 600, 1060))
apparel_product("harbour-gaiter", "Harbour Neck Gaiter", gaiter,
                {"Ink": (ICE, INK, LIME)},
                None, 29,
                "<p>Brushed fleece tube that pulls up over your nose when the wind picks up on the ridge.</p>",
                ["Accessories", "Headwear"], "STR-HGT", 80, "Accessories", (1.7, 600, 760))



# ---------------------------------------------------------------- CSV

META = {
    "flex": "Flex (product.metafields.custom.flex)",
    "shape": "Shape (product.metafields.custom.shape)",
    "terrain": "Terrain (product.metafields.custom.terrain)",
    "level": "Rider level (product.metafields.custom.rider_level)",
}
COLUMNS = ["Handle", "Title", "Body (HTML)", "Vendor", "Type", "Tags", "Published",
           "Option1 Name", "Option1 Value", "Option2 Name", "Option2 Value",
           "Variant SKU", "Variant Grams", "Variant Inventory Tracker", "Variant Inventory Qty",
           "Variant Inventory Policy", "Variant Fulfillment Service", "Variant Price",
           "Variant Compare At Price", "Variant Requires Shipping", "Variant Taxable",
           "Image Src", "Image Position", "Image Alt Text", "Gift Card", "Variant Image",
           "Variant Weight Unit", "Status"] + list(META.values())


def stock(handle, i):
    return 4 + (sum(map(ord, handle)) + i * 7) % 14


rows = []
for p in PRODUCTS:
    combos = []
    for v1 in p.get("values", ["Default Title"]):
        for v2 in p.get("values2", [None]):
            combos.append((v1, v2))
    for i, (v1, v2) in enumerate(combos):
        r = {c: "" for c in COLUMNS}
        r["Handle"] = p["handle"]
        if i == 0:
            r.update({"Title": p["title"], "Body (HTML)": p["body"], "Vendor": "Strive", "Type": p["type"],
                      "Tags": ", ".join(p["tags"]), "Published": "TRUE", "Gift Card": "FALSE",
                      "Status": "active"})
            specs = p.get("specs")
            if specs:
                r[META["flex"]] = specs["flex"]
                r[META["shape"]] = specs["shape"]
                r[META["terrain"]] = ", ".join(specs["terrain"])
                r[META["level"]] = specs["level"]
        r["Option1 Name"] = p.get("option", "Title") if i == 0 else ""
        r["Option1 Value"] = v1
        if v2:
            r["Option2 Name"] = p["option2"] if i == 0 else ""
            r["Option2 Value"] = v2
        price = p["price"] + (p.get("wide_extra", 0) if v1.endswith("W") else 0)
        slug = "-".join(x for x in (v1, v2) if x and x != "Default Title").upper()
        r.update({"Variant SKU": f'{p["sku"]}-{slug}' if slug else p["sku"],
                  "Variant Grams": p["grams"], "Variant Inventory Tracker": "shopify",
                  "Variant Inventory Qty": 0 if v1 in p.get("sold_out", []) else stock(p["handle"], i),
                  "Variant Inventory Policy": "deny", "Variant Fulfillment Service": "manual",
                  "Variant Price": f"{price:.2f}",
                  "Variant Compare At Price": f'{p["compare"]:.2f}' if p.get("compare") else "",
                  "Variant Requires Shipping": "TRUE", "Variant Taxable": "TRUE",
                  "Variant Weight Unit": "kg"})
        color = v2 if p.get("color_images") else (v1 if p.get("color_images_opt1") else None)
        ci = p.get("color_images") or p.get("color_images_opt1") or {}
        if color and color in ci:
            r["Variant Image"] = IMAGE_BASE + ci[color] + ".png"
        if i < len(p["images"]):
            r["Image Src"] = IMAGE_BASE + p["images"][i] + ".png"
            r["Image Position"] = i + 1
            r["Image Alt Text"] = p["title"]
        rows.append(r)
    # extra image rows when there are more images than variants
    for j in range(len(combos), len(p["images"])):
        r = {c: "" for c in COLUMNS}
        r.update({"Handle": p["handle"], "Image Src": IMAGE_BASE + p["images"][j] + ".png",
                  "Image Position": j + 1, "Image Alt Text": p["title"]})
        rows.append(r)

with open("products.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLUMNS)
    w.writeheader()
    w.writerows(rows)

print(f"{len(PRODUCTS)} products, {len(rows)} rows, {len(os.listdir('svg'))} images")
