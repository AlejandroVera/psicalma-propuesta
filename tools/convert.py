#!/usr/bin/env python3
"""Convierte la propuesta HTML de Psicalma en plantillas JSON de Elementor.

Reglas: estilos inline, escala tipográfica 16 / 24 / clamp(32px,4.5vw,48px),
<style> solo para media queries con clases propias (prefijo pa-), imágenes por URL
de WordPress, widgets nativos para cabeceras, bloques de texto + imagen, FAQ y botones.
"""
import copy, json, logging, re, random, string, sys
from pathlib import Path
import cssutils
from bs4 import BeautifulSoup, NavigableString, Tag
from premailer import Premailer
import soupsieve as sv

cssutils.log.setLevel(logging.CRITICAL)
SRC = Path("/home/claude/psicalma-propuesta")
OUT = Path("/home/claude/elementor/out"); OUT.mkdir(parents=True, exist_ok=True)
WP = "https://psicalmaelalma.com/wp-content/uploads/2026/12/psicalma-"
SITE = "https://psicalmaelalma.com/"
LINKS = {"index.html": SITE, "sobre-mi.html": SITE + "sobre-mi-psicalma-el-alma/",
         "terapias.html": SITE + "psicalma-el-alma-terapias/", "terapia-online.html": SITE + "terapia-online/",
         "terapia-presencial.html": SITE + "terapia-presencial/", "tipos-de-terapia.html": SITE + "tipos-de-terapia/",
         "cuentos-para-el-alma.html": SITE + "cuentos-para-el-alma-psicalma-el-alma/",
         "preguntas-frecuentes.html": SITE + "preguntas-frecuentes/", "contacto.html": SITE + "contacto/"}
HEADLINE = "clamp(32px,4.5vw,48px)"
C = dict(papel="#F8F6F0", blanco="#FFFEFB", azul="#EAF2F6", honda="#365C74", pizarra="#4E6A80", tinta="#2C4D62",
         salvia="#7E9475", lago="#497D9D", suave="#6F8796", filo="rgba(54,92,116,.2)")
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Pinyon+Script'
         '&family=Newsreader:ital,opsz,wght@0,6..72,300;0,6..72,400;0,6..72,500;1,6..72,300;1,6..72,400'
         '&family=DM+Sans:opsz,wght@9..40,300;9..40,400;9..40,500&display=swap">')
BASE = "font-family:'DM Sans',system-ui,sans-serif;font-weight:300;font-size:16px;line-height:1.6;color:#2C4D62;text-align:left"


def rid():
    return "".join(random.choice("0123456789abcdef") for _ in range(7))


# ---------------------------------------------------------------- CSS
def px_of(v):
    v = v.strip()
    m = re.match(r"clamp\(([^,]+),([^,]+),([^)]+)\)", v)
    if m: v = m.group(3)
    m = re.match(r"([\d.]+)px", v.strip())
    return float(m.group(1)) if m else None


def level(px):
    if px is None: return None
    if px >= 38: return "H"
    if px >= 19: return "S"
    return "B"


SIZE = {"H": HEADLINE, "S": "24px", "B": "16px"}
LH = {"H": "1.15", "S": "1.3", "B": "1.6"}


def norm_decls(text):
    """Normaliza font-size y font: shorthand a la escala 16/24/48."""
    def fs(m):
        lv = level(px_of(m.group(1)))
        return f"font-size:{SIZE[lv]};line-height:{LH[lv]}" if lv else m.group(0)
    text = re.sub(r"font-size:\s*([^;}]+)", fs, text)

    def fsh(m):
        pre, size, lh, fam = m.group(1) or "", m.group(2), m.group(3), m.group(4)
        lv = level(px_of(size))
        if not lv: return m.group(0)
        return f"font:{pre}{SIZE[lv]}/{LH[lv]} {fam}"
    text = re.sub(r"font:\s*((?:italic |normal )?(?:\d00 )?)(clamp\([^)]*\)|[\d.]+px)(?:/([\d.]+))?\s+([^;}]+)", fsh, text)
    return text


def prep_css():
    css = (SRC / "css/estilo.css").read_text()
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    root = re.search(r":root\{(.*?)\}\n", css, re.S).group(1)
    vars_ = dict(re.findall(r"--([\w-]+):([^;]+?)(?:;|$)", root.replace("\n", "")))
    css = css.replace(re.search(r":root\{.*?\}\n", css, re.S).group(0), "")
    css = re.sub(r"\s*var\(--grano\)", "", css)
    for _ in range(3):
        css = re.sub(r"var\(--([\w-]+)\)", lambda m: vars_[m.group(1)].strip(), css)

    def cmix(m):  # color-mix(in srgb,#RRGGBB N%,transparent) -> rgba
        h, pc = m.group(1), float(m.group(2)) / 100
        return f"rgba({int(h[0:2],16)},{int(h[2:4],16)},{int(h[4:6],16)},{pc:g})"
    css = re.sub(r"color-mix\(in srgb,\s*#([0-9A-Fa-f]{6})\s+(\d+)%,\s*transparent\)", cmix, css)
    for _ in range(3):
        css = re.sub(r"var\(--([\w-]+)\)", lambda m: vars_[m.group(1)].strip(), css)
    def blk(m):
        d = m.group(1)
        n = norm_decls(d)
        if n != d:  # tamaño normalizado: la altura de línea de referencia manda
            first = True
            parts = []
            for x in n.split(";"):
                if x.strip().startswith("line-height") and not first: continue
                if x.strip().startswith("line-height"): first = False
                parts.append(x)
            # la line-height añadida por norm va justo tras el font-size: conservar solo esa
            n = ";".join(parts)
        return "{" + n + "}"
    css = re.sub(r"\{([^{}]*)\}", blk, css)
    # max-width fijos grandes -> min(Xpx,88vw)
    css = re.sub(r"(?<!\()max-width:(\d{3,4})px", r"max-width:min(\1px,88vw)", css)
    # reset para que el tema (Divi) no meta rellenos en los elementos
    reset = ("div,p,a,span,li,ul,ol,h1,h2,h3,h4,figure,figcaption,blockquote,article,section,img,picture,nav,header,footer,"
             "label,dl,dt,dd,i,em,b,strong,small,cite,svg,button,form,input,select,textarea{box-sizing:border-box;min-width:0}"
             "h1,h2,h3,h4,p,ul,ol,li,dl,dt,dd,figure,blockquote{padding:0;border:0}"
             "h1,h2,h3,h4{font-weight:400}a{color:inherit;text-decoration:none}")
    css += "p,li,h1,h2,h3,h4,blockquote,dd,dt,figcaption,summary{overflow-wrap:break-word}.circulo{flex:none}"
    css += "nav ul{gap:18px}.bar{gap:18px}nav li{flex:none}nav a{white-space:nowrap}.logo{flex:none}.bar .btn{white-space:nowrap;flex:none}"
    css = css.replace(".pie-logo{display:flex;align-items:center;gap:12px;white-space:nowrap;", ".pie-logo{display:flex;align-items:center;gap:12px;")
    return reset + css


def _rules(body):
    out = []
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", body):
        sel, decl = m.group(1).strip(), m.group(2).strip()
        if sel: out.append((sel, decl))
    return out


def split_css(css):
    """Devuelve (reglas base, [(media, [(selector, decls)])]) con un parser propio."""
    base_txt, medias, i = "", [], 0
    while True:
        j = css.find("@media", i)
        if j < 0: base_txt += css[i:]; break
        base_txt += css[i:j]
        k = css.index("{", j); q = css[j + 6:k].strip()
        depth, n = 1, k + 1
        while depth:
            if css[n] == "{": depth += 1
            elif css[n] == "}": depth -= 1
            n += 1
        body = css[k + 1:n - 1]; i = n
        if "reduced-motion" in q: continue
        q = re.sub(r"max-width:\s*1040px", "max-width:1024px", q)
        q = re.sub(r"max-width:\s*860px", "max-width:820px", q)
        if not q.startswith("("): q = q
        medias.append((q, _rules(body)))
    return _rules(base_txt), medias


SKIP = re.compile(r":hover|:focus|::-webkit|::placeholder|\.rev\b|\.in\b|\babierto\b|\[open\]|html|^body$")


def pseudo_to_elements(soup, base):
    """Convierte ::before/::after en <i> reales para poder llevar estilos inline."""
    out = []
    for sel, decl in base:
        parts = [s.strip() for s in sel.split(",")]
        keep = []
        for s in parts:
            m = re.match(r"(.*?)::?(before|after)$", s)
            if not m:
                keep.append(s); continue
            host, kind = m.group(1).strip(), m.group(2)
            cls = f"ps-{kind}"
            try: hosts = sv.select(host, soup)
            except Exception: continue
            for h in hosts:
                if not h.find(class_=cls, recursive=False):
                    i = soup.new_tag("i"); i["class"] = [cls]; i["aria-hidden"] = "true"
                    (h.insert(0, i) if kind == "before" else h.append(i))
            out.append((f"{host} > i.{cls}", decl.replace('content: ""', "").replace("content: \"\"", "")))
        if keep: out.append((",".join(keep), decl))
    return out


# ---------------------------------------------------------------- HTML
def load(page):
    soup = BeautifulSoup((SRC / page).read_text(), "html.parser")
    for t in soup.select(".rev"): t["class"] = [c for c in t["class"] if c != "rev"]
    for m in soup.select(".muestra"): m.decompose()
    for img in soup.find_all(["img", "source"]):
        for a in ("src", "srcset"):
            if img.get(a, "").startswith("img/"):
                img[a] = WP + img[a][4:].replace("/", "-")
    for a in soup.find_all("a", href=True):
        if a["href"].startswith("http://linkedin.com"): a["href"] = a["href"].replace("http://linkedin.com", "https://www.linkedin.com")
        h = a["href"]; base_, _, frag = h.partition("#")
        if base_ in LINKS: a["href"] = LINKS[base_] + (("#" + frag) if frag else "")
        elif h.startswith("#") and page != "index.html": pass
    car = soup.find(id="carril")
    if car:
        js = (SRC / "js/web.js").read_text()
        voces = re.findall(r'\["([^"]+)", "([^"]+)"\]', js)
        for n, t in voces:
            fig = soup.new_tag("figure"); fig["class"] = ["voz"]
            bq = soup.new_tag("blockquote"); bq.string = f"«{t}»"
            fc = soup.new_tag("figcaption"); fc.string = n
            fig.append(bq); fig.append(fc); car.append(fig)
    return soup


def inline(soup, css_base):
    rules = [(s, d) for s, d in css_base if not SKIP.search(s)]
    css = "\n".join(f"{s}{{{d}}}" for s, d in rules)
    html = f"<html><head><style>{css}</style></head><body>{soup.body.decode_contents()}</body></html>"
    p = Premailer(html, keep_style_tags=False, remove_classes=False, strip_important=False,
                  disable_validation=True, cssutils_logging_level=logging.CRITICAL, allow_network=False,
                  disable_leftover_css=True, align_floating_images=False, capitalize_float_margin=False)
    out = BeautifulSoup(p.transform(), "html.parser")
    for t in out.find_all(style=True):
        t["style"] = clean_style(t["style"])
        if not t["style"]: del t["style"]
    return out


def clean_style(s):
    s = re.sub(r"\s*;\s*", ";", s.strip()).strip(";")
    s = re.sub(r"clamp\(([^)]*)\)", lambda m: "clamp(" + m.group(1).replace(", ", ",").replace(" ,", ",") + ")", s)
    s = re.sub(r":\s+", ":", s)
    s = s.replace("var(--grano)", "")
    return s


MEDIA_N = [0]


def media_css(soup, medias):
    """Reglas de media query con clases pa-* puestas en los propios elementos."""
    blocks = []
    for q, rules in medias:
        lines = []
        for sel, decl in rules:
            if SKIP.search(sel) or "::" in sel: continue
            try: els = sv.select(sel, soup)
            except Exception: continue
            if not els: continue
            MEDIA_N[0] += 1; cls = f"pa-m{MEDIA_N[0]}"
            for e in els: e["class"] = e.get("class", []) + [cls]
            d = ";".join(x.strip() + " !important" for x in norm_decls(decl).split(";") if x.strip())
            lines.append(f".{cls}{{{d}}}")
        if lines: blocks.append(f"@media {q}{{{''.join(lines)}}}")
    # grids de 3+ columnas: 2 en tablet, 1 en móvil; tarjetas con menos relleno en móvil pequeño
    g3, cards = [], []
    for e in soup.find_all(style=True):
        st = e["style"]
        if re.search(r"grid-template-columns:\s*repeat\([34],", st) or re.search(r"grid-template-columns:\s*minmax\(0,\s*1\.4fr\)\s*repeat\(3", st):
            MEDIA_N[0] += 1; c = f"pa-g{MEDIA_N[0]}"; e["class"] = e.get("class", []) + [c]; g3.append(c)
        if any(k in e.get("class", []) for k in ("precio", "dato", "voz", "cuerpo")) or (e.name == "li" and e.parent and "estudios" in e.parent.get("class", [])):
            MEDIA_N[0] += 1; c = f"pa-c{MEDIA_N[0]}"; e["class"] = e.get("class", []) + [c]; cards.append(c)
    if g3:
        blocks.append("@media (max-width:1024px){" + "".join(f".{c}{{grid-template-columns:repeat(2,minmax(0,1fr)) !important}}" for c in g3) + "}")
        blocks.append("@media (max-width:680px){" + "".join(f".{c}{{grid-template-columns:minmax(0,1fr) !important}}" for c in g3) + "}")
    if cards:
        blocks.append("@media (max-width:480px){" + "".join(f".{c}{{padding:20px 16px !important}}" for c in cards) + "}")
    return blocks


def scoped_css(node, blocks):
    """Solo las reglas cuyas clases existen dentro de este nodo."""
    present = set()
    for e in [node] + node.find_all(True):
        present.update(c for c in e.get("class", []) if c.startswith("pa-"))
    out = []
    for b in blocks:
        q, body = b.split("{", 1)
        rules = re.findall(r"\.(pa-[\w]+)\{([^}]*)\}", body)
        keep = "".join(f".{c}{{{d}}}" for c, d in rules if c in present)
        if keep: out.append(f"{q}{{{keep}}}")
    return ("<style>" + "".join(out) + "</style>") if out else ""


def strip_classes(node):
    for e in [node] + node.find_all(True):
        if e.has_attr("class"):
            k = [c for c in e["class"] if c.startswith("pa-")]
            if k: e["class"] = k
            else: del e["class"]
    return node


def html_widget(node, blocks, wrap=True, extra=""):
    node = copy.copy(node)
    css = scoped_css(node, blocks)
    strip_classes(node)
    inner = str(node)
    if wrap: inner = f'<div style="{BASE}">{inner}</div>'
    return {"id": rid(), "elType": "widget", "widgetType": "html", "settings": {"html": css + inner + extra}, "elements": []}


# ---------------------------------------------------------------- Elementor
def pad(t, r, b=None, l=None):
    b = t if b is None else b; l = r if l is None else l
    return {"unit": "px", "top": str(t), "right": str(r), "bottom": str(b), "left": str(l), "isLinked": False}


def section(children, bg=None, v=(104, 104), full=False, extra=None):
    t, b = v
    s = {"content_width": "full" if full else "boxed", "flex_direction": "column", "flex_gap": {"unit": "px", "size": 0, "column": "0", "row": "0"},
         "padding": pad(t, 0 if full else 60, b), "padding_tablet": pad(round(t * .75), 0 if full else 20, round(b * .75)),
         "padding_mobile": pad(round(t * .55), 0 if full else 16, round(b * .55))}
    if not full: s["boxed_width"] = {"unit": "px", "size": 1240}
    if bg: s.update({"background_background": "classic", "background_color": bg})
    if extra: s.update(extra)
    return {"id": rid(), "elType": "container", "settings": s, "elements": children, "isInner": False}


def inner(children, **s):
    return {"id": rid(), "elType": "container", "settings": s, "elements": children, "isInner": True}


def typo(fam, lv, weight="400", style=None, ls=None, tt=None):
    sz = {"H": (48, 38, 30), "S": (24, 22, 20), "B": (16, 16, 15)}[lv]
    t = {"typography_typography": "custom", "typography_font_family": fam, "typography_font_weight": weight,
         "typography_font_size": {"unit": "px", "size": sz[0]}, "typography_font_size_tablet": {"unit": "px", "size": sz[1]},
         "typography_font_size_mobile": {"unit": "px", "size": sz[2]},
         "typography_line_height": {"unit": "em", "size": float(LH[lv])}}
    if style: t["typography_font_style"] = style
    if ls is not None: t["typography_letter_spacing"] = {"unit": "px", "size": ls}
    if tt: t["typography_text_transform"] = tt
    return t


def w_heading(html, tag="h2", lv="H", color=C["honda"], align=None, fam="Newsreader", ls=-0.5):
    s = {"title": html, "header_size": tag, "title_color": color, **typo(fam, lv, ls=ls)}
    if align: s["align"] = align
    return {"id": rid(), "elType": "widget", "widgetType": "heading", "settings": s, "elements": []}


def w_text(html, color=C["tinta"], align=None, lv="B", fam="DM Sans", weight="300", **kw):
    s = {"editor": html, "text_color": color, **typo(fam, lv, weight=weight, **kw)}
    if align: s["align"] = align
    return {"id": rid(), "elType": "widget", "widgetType": "text-editor", "settings": s, "elements": []}


def w_etiqueta(text, align=None):
    return w_text(f"<p>{text}</p>", color=C["salvia"], align=align, weight="500", ls=2.4, tt="uppercase")


def w_button(text, url, primary=True):
    s = {"text": text, "link": {"url": url, "is_external": "", "nofollow": ""},
         **typo("Newsreader", "B", style="italic"),
         "border_radius": {"unit": "px", "top": "999", "right": "999", "bottom": "999", "left": "999", "isLinked": True},
         "text_padding": pad(16, 26)}
    if primary:
        s.update({"background_color": C["pizarra"], "button_text_color": C["blanco"], "button_background_hover_color": C["honda"], "hover_color": C["blanco"]})
    else:
        s.update({"background_color": "rgba(0,0,0,0)", "button_text_color": C["pizarra"], "border_border": "solid",
                  "border_width": {"unit": "px", "top": "1", "right": "1", "bottom": "1", "left": "1", "isLinked": True},
                  "border_color": C["pizarra"], "button_background_hover_color": C["blanco"], "hover_color": C["honda"]})
    return {"id": rid(), "elType": "widget", "widgetType": "button", "settings": s, "elements": []}


def w_buttons(node, align="flex-start"):
    btns = []
    for a in node.find_all("a"):
        cls = " ".join(a.get("class", []))
        txt = a.get_text(" ", strip=True)
        btns.append(w_button(txt, a["href"], primary="btn-s" not in cls and "background:#4E6A80" in a.get("style", "").replace(" ", "") or "btn-p" in cls))
    return inner(btns, content_width="full", flex_direction="row", flex_wrap="wrap", flex_justify_content=align,
                 flex_gap={"unit": "px", "size": 12, "column": "12", "row": "12"}, padding=pad(28, 0, 0))


def w_image(src, alt, pos="50% 35%", h=(560, 460, 420), arch=True):
    s = {"image": {"url": src, "id": "", "alt": alt}, "image_size": "full", "width": {"unit": "%", "size": 100},
         "height": {"unit": "px", "size": h[0]}, "height_tablet": {"unit": "px", "size": h[1]}, "height_mobile": {"unit": "px", "size": h[2]},
         "object-fit": "cover", "custom_css": f"selector img{{object-position:{pos};}}"}
    if arch:
        s["image_border_radius"] = {"unit": "px", "top": "999", "right": "999", "bottom": "6", "left": "6", "isLinked": False}
        s.update({"image_box_shadow_box_shadow_type": "yes",
                  "image_box_shadow_box_shadow": {"horizontal": 0, "vertical": 30, "blur": 60, "spread": -40, "color": "rgba(44,77,98,.6)"}})
    return {"id": rid(), "elType": "widget", "widgetType": "image", "settings": s, "elements": []}


def text_column(col, blocks, h_tag="h2"):
    """Convierte la columna de texto en widgets nativos, en orden."""
    out, buf = [], []

    def flush():
        if buf:
            html = "".join(str(strip_classes(copy.copy(x))) for x in buf if isinstance(x, Tag))
            if html.strip(): out.append(w_text(html))
            buf.clear()
    for ch in col.children:
        if not isinstance(ch, Tag): continue
        cls = ch.get("class", [])
        if "etiqueta" in cls:
            flush(); out.append(w_etiqueta(ch.decode_contents()))
        elif ch.name in ("h1", "h2"):
            flush(); out.append(w_heading(ch.decode_contents().replace("<em>", f'<em style="color:{C["lago"]};font-style:italic">'), tag=ch.name))
        elif "acciones" in cls or (ch.find("a", class_="btn") and len(ch.get_text(strip=True)) < 80 and ch.name == "div"):
            flush(); out.append(w_buttons(ch))
        else:
            buf.append(ch)
    flush()
    return out


def native_duo(sec, grid, blocks, bg, h_tag="h2", v=(104, 104)):
    kids = [k for k in grid.children if isinstance(k, Tag)]
    img_first = "arco" in kids[0].get("class", [])
    arco = next(k for k in kids if "arco" in k.get("class", []))
    col = next(k for k in kids if "arco" not in k.get("class", []))
    im = arco.find("img")
    pos = re.search(r"object-position:([^;]+)", im.get("style", ""))
    pos = pos.group(1).strip() if pos else "50% 35%"
    img_c = inner([w_image(im["src"], im.get("alt", ""), pos)], content_width="full", width={"unit": "%", "size": 40},
                  width_tablet={"unit": "%", "size": 42}, width_mobile={"unit": "%", "size": 100})
    txt_c = inner(text_column(col, blocks, h_tag), content_width="full", width={"unit": "%", "size": 52},
                  width_tablet={"unit": "%", "size": 54}, width_mobile={"unit": "%", "size": 100}, flex_gap={"unit": "px", "size": 18, "column": "18", "row": "18"})
    row = inner([img_c, txt_c], content_width="full",
                flex_direction="row" if img_first else "row-reverse", flex_direction_mobile="column",
                flex_justify_content="space-between", flex_align_items="center",
                flex_gap={"unit": "px", "size": 0, "column": "0", "row": "0"},
                flex_gap_mobile={"unit": "px", "size": 32, "column": "32", "row": "32"})
    return section([row], bg=bg, v=v)


def native_lema_duo(sec, blocks):
    foto, texto = [k for k in sec.children if isinstance(k, Tag)]
    im = foto.find("img")
    pos = re.search(r"object-position:([^;]+)", im.get("style", ""))
    pos = (pos.group(1).strip() if pos else "50% 50%").split()
    p = texto.find("p"); a = texto.find("a")
    lema = p.decode_contents().replace("<i>", f'<i style="color:{C["lago"]}">')
    foto_c = inner([], content_width="full", width={"unit": "%", "size": 50}, width_mobile={"unit": "%", "size": 100},
                   min_height={"unit": "px", "size": 560}, min_height_tablet={"unit": "px", "size": 440}, min_height_mobile={"unit": "px", "size": 320},
                   background_background="classic", background_image={"url": im["src"], "id": ""}, background_size="cover",
                   background_position="initial", background_xpos={"unit": "%", "size": float(pos[0].strip('%'))},
                   background_ypos={"unit": "%", "size": float(pos[1].strip('%'))})
    txt_c = inner([w_heading(lema, tag="p", fam="Instrument Serif", color=C["pizarra"], ls=0), w_buttons(a.parent if a.parent is not texto else texto)],
                  content_width="full", width={"unit": "%", "size": 50}, width_mobile={"unit": "%", "size": 100},
                  flex_justify_content="center", padding=pad(96, 80), padding_tablet=pad(64, 40), padding_mobile=pad(48, 16))
    return section([inner([foto_c, txt_c], content_width="full", flex_direction="row", flex_direction_mobile="column",
                          flex_gap={"unit": "px", "size": 0, "column": "0", "row": "0"})],
                   bg=C["azul"], v=(0, 0), full=True)


def native_faq(sec, blocks):
    tabs = []
    for d in sec.find_all("details"):
        q = d.find("summary").get_text(" ", strip=True)
        body = d.find("div")
        tabs.append({"_id": rid(), "tab_title": q, "tab_content": str(strip_classes(copy.copy(body)))})
    acc = {"id": rid(), "elType": "widget", "widgetType": "accordion", "settings": {
        "tabs": tabs, "selected_icon": {"value": "fas fa-plus", "library": "fa-solid"},
        "selected_active_icon": {"value": "fas fa-minus", "library": "fa-solid"}, "icon_align": "right",
        "border_width": {"unit": "px", "size": 0}, "title_background": "rgba(0,0,0,0)", "content_background_color": "rgba(0,0,0,0)",
        "title_color": C["honda"], "tab_active_color": C["lago"], "icon_color": C["lago"], "icon_active_color": C["lago"],
        "title_typography_typography": "custom", "title_typography_font_family": "Newsreader", "title_typography_font_weight": "400",
        "title_typography_font_size": {"unit": "px", "size": 24}, "title_typography_font_size_tablet": {"unit": "px", "size": 22},
        "title_typography_font_size_mobile": {"unit": "px", "size": 20}, "title_typography_line_height": {"unit": "em", "size": 1.3},
        "title_padding": pad(24, 0), "content_color": C["tinta"],
        "content_typography_typography": "custom", "content_typography_font_family": "DM Sans", "content_typography_font_weight": "300",
        "content_typography_font_size": {"unit": "px", "size": 16}, "content_typography_font_size_tablet": {"unit": "px", "size": 16},
        "content_typography_font_size_mobile": {"unit": "px", "size": 15}, "content_typography_line_height": {"unit": "em", "size": 1.6},
        "content_padding": pad(0, 0, 22),
        "custom_css": f"selector .elementor-accordion-item{{border:0;border-top:1px solid {C['filo']};}}selector .elementor-accordion-item:last-child{{border-bottom:1px solid {C['filo']};}}"},
        "elements": []}
    return section([inner([acc], content_width="full", width={"unit": "px", "size": 880}, width_mobile={"unit": "%", "size": 100})], bg=C["blanco"])


def native_centro(sec, blocks, bg):
    col = sec.find(class_="centro-col") or sec
    ws = []
    for ch in col.children:
        if not isinstance(ch, Tag): continue
        if ch.name in ("h1", "h2"): ws.append(w_heading(ch.decode_contents(), tag=ch.name, align="center"))
        elif ch.name == "p": ws.append(w_text(f"<p>{ch.decode_contents()}</p>", align="center"))
        elif ch.find("a"): ws.append(w_buttons(ch, align="center"))
    return section(ws, bg=bg, extra={"flex_align_items": "center"})


def w_form():
    F = lambda typ, label, ph="", req=False, width="50", **kw: {"_id": rid(), "field_type": typ, "field_label": label, "placeholder": ph,
                                                               "required": "true" if req else "", "width": width, **kw}
    fields = [F("text", "Nombre", "Tu nombre", True, custom_id="nombre"), F("number", "Edad", custom_id="edad"),
              F("email", "Correo electrónico", "Tu correo", True, custom_id="email"), F("tel", "Teléfono", custom_id="telefono"),
              F("select", "¿Cómo me has conocido?", field_options="Elige una opción|\nRecomendación\nRedes sociales\nGoogle", custom_id="origen"),
              F("select", "¿Es tu primera terapia?", field_options="Elige una opción|\nSí\nNo", custom_id="primera"),
              F("text", "Disponibilidad", "Por ejemplo: tardes entre semana", width="100", custom_id="disponibilidad"),
              F("textarea", "Motivo de consulta", width="100", rows=4, custom_id="motivo"),
              F("acceptance", "Privacidad", width="100", required="true", custom_id="privacidad",
                acceptance_text='Acepto la <a href="https://psicalmaelalma.com/politica-de-privacidad-3/">política de privacidad</a>.')]
    s = {"form_name": "Contacto Psicalma", "form_fields": fields, "input_size": "md", "show_labels": "yes",
         "button_text": "Enviar", "button_size": "md", "button_width": "", "button_align": "start",
         "submit_actions": ["email"], "email_to": "info@psicalmaelalma.com", "email_subject": "Nueva solicitud desde la web de Psicalma",
         "email_content": "[all-fields]", "email_from_name": "Psicalma el alma", "email_reply_to": "[field id=\"email\"]",
         "custom_messages": "yes", "success_message": "Gracias por escribirme. Te responderé lo antes posible.",
         "error_message": "Ha habido un error. Escríbeme por WhatsApp al 685 01 24 92.",
         "required_field_message": "Este campo es obligatorio.", "invalid_message": "Revisa los datos: hay algún campo que no es válido.",
         "column_gap": {"unit": "px", "size": 20}, "row_gap": {"unit": "px", "size": 18},
         "label_color": C["suave"], "label_typography_typography": "custom", "label_typography_font_family": "DM Sans",
         "label_typography_font_weight": "500", "label_typography_font_size": {"unit": "px", "size": 16},
         "label_typography_font_size_tablet": {"unit": "px", "size": 16}, "label_typography_font_size_mobile": {"unit": "px", "size": 15},
         "label_typography_line_height": {"unit": "em", "size": 1.6},
         "field_text_color": C["tinta"], "field_typography_typography": "custom", "field_typography_font_family": "DM Sans",
         "field_typography_font_weight": "300", "field_typography_font_size": {"unit": "px", "size": 16},
         "field_typography_font_size_tablet": {"unit": "px", "size": 16}, "field_typography_font_size_mobile": {"unit": "px", "size": 15},
         "field_typography_line_height": {"unit": "em", "size": 1.6},
         "field_background_color": C["papel"], "field_border_color": C["filo"],
         "field_border_width": {"unit": "px", "top": "1", "right": "1", "bottom": "1", "left": "1", "isLinked": True},
         "field_border_radius": {"unit": "px", "top": "8", "right": "8", "bottom": "8", "left": "8", "isLinked": True},
         "button_background_color": C["pizarra"], "button_text_color": C["blanco"], "button_background_hover_color": C["honda"],
         "button_typography_typography": "custom", "button_typography_font_family": "Newsreader", "button_typography_font_style": "italic",
         "button_typography_font_weight": "400", "button_typography_font_size": {"unit": "px", "size": 16},
         "button_typography_font_size_tablet": {"unit": "px", "size": 16}, "button_typography_font_size_mobile": {"unit": "px", "size": 15},
         "button_typography_line_height": {"unit": "em", "size": 1.6},
         "button_border_radius": {"unit": "px", "top": "999", "right": "999", "bottom": "999", "left": "999", "isLinked": True},
         "button_text_padding": pad(14, 28),
         "message_typography_typography": "custom", "message_typography_font_family": "Newsreader",
         "message_typography_font_size": {"unit": "px", "size": 16}, "message_typography_font_size_tablet": {"unit": "px", "size": 16},
         "message_typography_font_size_mobile": {"unit": "px", "size": 15}, "success_message_color": C["lago"],
         "_background_background": "classic", "_background_color": C["blanco"], "_border_border": "solid",
         "_border_width": {"unit": "px", "top": "1", "right": "1", "bottom": "1", "left": "1", "isLinked": True}, "_border_color": C["filo"],
         "_border_radius": {"unit": "px", "top": "8", "right": "8", "bottom": "8", "left": "8", "isLinked": True},
         "_padding": pad(36, 36), "_padding_mobile": pad(22, 18)}
    return {"id": rid(), "elType": "widget", "widgetType": "form", "settings": s, "elements": []}


def contact_section(sec, grid, blocks, bg):
    """Columna izquierda en HTML, derecha con formulario nativo + RGPD."""
    kids = [k for k in grid.children if isinstance(k, Tag)]
    left, right = kids[0], kids[1]
    rgpd = right.find(class_="rgpd")
    wl = html_widget(left, blocks)
    wr = [w_form()] + ([html_widget(rgpd, blocks)] if rgpd else [])
    row = inner([inner([wl], content_width="full", width={"unit": "%", "size": 38}, width_mobile={"unit": "%", "size": 100}),
                 inner(wr, content_width="full", width={"unit": "%", "size": 56}, width_mobile={"unit": "%", "size": 100},
                       flex_gap={"unit": "px", "size": 18, "column": "18", "row": "18"})],
                content_width="full", flex_direction="row", flex_direction_mobile="column", flex_justify_content="space-between",
                flex_gap={"unit": "px", "size": 0, "column": "0", "row": "0"}, flex_gap_mobile={"unit": "px", "size": 32, "column": "32", "row": "32"})
    return section([row], bg=bg)


def header_widget(soup, blocks, page):
    h = soup.find("header")
    for a in h.find_all("a"):
        if a.get("aria-current"): del a["aria-current"]
        if a.find_parent("nav") and a.get("href") == LINKS.get(page): a["aria-current"] = "page"; a["style"] = a.get("style", "") + f";border-bottom:1px solid {C['salvia']}"
    for u in h.select("ul.sub"):
        u["data-sub"] = "1"
    js = """<script>(function(){var h=document.currentScript.previousElementSibling.querySelector('header');if(!h)return;
var b=h.querySelector('#menuBtn'),n=h.querySelector('#menu'),abierto=false;
h.querySelectorAll('[data-sub]').forEach(function(s){var li=s.parentNode;
li.addEventListener('mouseenter',function(){if(!abierto)s.style.setProperty('display','flex','important');});
li.addEventListener('mouseleave',function(){if(!abierto)s.style.removeProperty('display');});});
b&&b.addEventListener('click',function(){abierto=!abierto;b.setAttribute('aria-expanded',abierto);
if(abierto){n.style.cssText='display:block !important;position:absolute;top:74px;left:0;right:0;background:#F8F6F0;border-bottom:1px solid rgba(54,92,116,.2);padding:12px max(5vw,18px) 24px;z-index:30';
n.querySelector('ul').style.cssText='display:flex;flex-direction:column;gap:4px;list-style:none;margin:0;padding:0;font-size:16px';
n.querySelectorAll('a').forEach(function(a){a.style.display='block';a.style.padding='12px 0';});
n.querySelectorAll('[data-sub]').forEach(function(s){s.style.cssText='display:flex !important;flex-direction:column;position:static;border:0;box-shadow:none;background:none;padding:0 0 0 16px;margin:0;list-style:none';});}
else{n.style.cssText='';}});})();</script>"""
    w = html_widget(h, blocks, wrap=True, extra=js)
    w["settings"]["html"] = FONTS + w["settings"]["html"]
    return section([w], v=(0, 0), full=True, extra={"sticky": "top", "sticky_on": ["desktop", "tablet", "mobile"], "z_index": 50})


def carousel_js():
    return """<script>(function(){var r=document.currentScript.previousElementSibling,c=r.querySelector('#carril');if(!c)return;
function paso(d){var v=c.querySelector('figure');c.scrollBy({left:d*((v?v.getBoundingClientRect().width:300)+24),behavior:'smooth'});}
var p=r.querySelector('#prev'),n=r.querySelector('#next');p&&p.addEventListener('click',function(){paso(-1)});n&&n.addEventListener('click',function(){paso(1)});})();</script>"""


def convert(page, css_base, medias, title, ld=None):
    MEDIA_N[0] = 0
    soup = load(page)
    base = pseudo_to_elements(soup, css_base)
    out = inline(soup, base)
    blocks = media_css(out, medias)
    content = [header_widget(out, blocks, page)]
    main = out.find("main")
    for sec in main.find_all(recursive=False):
        n0 = len(content)
        cls = sec.get("class", [])
        st = sec.get("style", "")
        bgm = re.search(r"background(?:-color)?:\s*(#[0-9A-Fa-f]{6}|rgb[^;]+)", st)
        bg = bgm.group(1) if bgm else C["papel"]
        wrap = sec.find(class_="wrap", recursive=False)
        grid = wrap.find(True, recursive=False) if wrap else None
        if "cab" in cls:
            content.append(native_duo(sec, sec.find(class_="cab-grid"), blocks, bg, v=(88, 96)))
        elif "lema-duo" in cls:
            content.append(native_lema_duo(sec, blocks))
        elif wrap and grid is not None and ("duo" in grid.get("class", []) or ("duo-form" not in grid.get("class", []) and grid.find(class_="arco", recursive=False) and len([k for k in grid.children if isinstance(k, Tag)]) == 2 and "contacto" not in grid.get("class", []) and "sobre" not in grid.get("class", []) and "nace" not in grid.get("class", []))):
            content.append(native_duo(sec, grid, blocks, bg))
        elif wrap and (sec.find("form") or (grid is not None and "duo-form" in grid.get("class", []))):
            g = sec.find(class_="duo-form") or sec.find(class_="contacto")
            content.append(contact_section(sec, g, blocks, bg))
        elif wrap and sec.find("details"):
            content.append(native_faq(sec, blocks))
        elif wrap and (sec.find(class_="centro-col") or (grid is not None and grid.name == "h2")):
            content.append(native_centro(sec, blocks, bg))
        elif "band" in cls and wrap:
            w = copy.copy(wrap); w.name = "div"
            w["style"] = re.sub(r"padding:[^;]*;?|max-width:[^;]*;?|margin:[^;]*;?", "", w.get("style", ""))
            extra = carousel_js() if w.find(id="carril") else ""
            content.append(section([html_widget(w, blocks, extra=extra)], bg=bg))
        else:
            content.append(section([html_widget(sec, blocks)], v=(0, 0), full=True))
        if sec.get("id") and len(content) > n0:
            content[-1]["settings"]["_element_id"] = sec["id"]
    foot = html_widget(out.find("footer"), blocks)
    if ld:
        foot["settings"]["html"] += "".join('<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>" for d in ld)
    content.append(section([foot], bg=C["papel"], v=(0, 0), full=True))
    return {"version": "0.4", "title": title, "type": "page", "content": content, "page_settings": {"template": "elementor_canvas"}}


PAGES = [("index.html", "Psicalma · Inicio"), ("sobre-mi.html", "Psicalma · Sobre mí"), ("terapias.html", "Psicalma · Terapias"),
         ("terapia-online.html", "Psicalma · Terapia online"), ("terapia-presencial.html", "Psicalma · Terapia presencial"),
         ("tipos-de-terapia.html", "Psicalma · Tipos de terapia"), ("cuentos-para-el-alma.html", "Psicalma · Cuentos para el alma"),
         ("preguntas-frecuentes.html", "Psicalma · Preguntas frecuentes"), ("contacto.html", "Psicalma · Contacto")]

if __name__ == "__main__":
    css_base, medias = split_css(prep_css())
    sys.path.insert(0, str(SRC / "tools"))
    import build
    import importlib
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer",
         "text": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", " ".join(ps))).strip()}} for q, ps in build.FAQ]}
    neg = dict(build.NEGOCIO); neg["image"] = WP + "cristina-terraza-hero.jpg"; neg["logo"] = WP + "emblema-rosa.png"
    for page, title in (PAGES if len(sys.argv) < 2 else [p for p in PAGES if p[0] in sys.argv[1:]]):
        ld = [neg] if page == "index.html" else ([faq_ld] if page == "preguntas-frecuentes.html" else None)
        data = convert(page, css_base, medias, title, ld)
        (OUT / page.replace(".html", ".json")).write_text(json.dumps(data, ensure_ascii=False))
        print(page, len(data["content"]), "secciones", round(len(json.dumps(data, ensure_ascii=False).encode()) / 1024), "KB")
