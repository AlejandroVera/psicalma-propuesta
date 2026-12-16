#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
from bs4 import BeautifulSoup

OUT = Path("/home/claude/elementor/out")
OK_FS = {"16px", "24px", "clamp(32px,4.5vw,48px)"}
SCALES = {(48, 38, 30), (24, 22, 20), (16, 16, 15)}


def walk(els):
    for e in els:
        yield e
        yield from walk(e.get("elements", []))


def audit(f):
    d = json.loads(f.read_text())
    raw = f.read_text()
    els = list(walk(d["content"]))
    htmls = [e["settings"]["html"] for e in els if e.get("widgetType") == "html"]
    natives = [e for e in els if e.get("elType") == "widget" and e.get("widgetType") != "html"]
    secs = [e for e in d["content"]]
    r = {"secciones": len(secs), "KB": round(len(raw.encode()) / 1024), "data:image": raw.count("data:image"),
         "rem": len(re.findall(r"font-size:\s*[\d.]+rem", raw))}
    fs = set()
    bad = []
    for h in htmls:
        for m in re.finditer(r"font-size:\s*([^;\"'!}]+)", h):
            v = m.group(1).strip()
            fs.add(v)
            if v not in OK_FS: bad.append(v)
        for m in re.finditer(r"font:\s*[^;\"]*?(clamp\([^)]*\)|[\d.]+px)/", h):
            v = m.group(1); fs.add(v)
            if v not in OK_FS: bad.append(v)
    r["font-sizes"] = sorted(fs); r["fuera_escala"] = sorted(set(bad))
    # natives
    nb = []
    for w in natives:
        s = w["settings"]
        for k, v in s.items():
            if k.endswith("font_size") and isinstance(v, dict):
                tri = (v["size"], s.get(k + "_tablet", {}).get("size"), s.get(k + "_mobile", {}).get("size"))
                if tri not in SCALES: nb.append((w["widgetType"], k, tri))
    r["nativos_fuera_escala"] = nb
    big = [m.group(0) for h in htmls for m in re.finditer(r"font-size:\s*(3\d|[4-9]\d)px", h)]
    r["fijos>=30"] = big
    # grids sin media
    nomq = []; ghost = []; contents = 0; noshrink = 0
    for h in htmls:
        s = BeautifulSoup(h, "html.parser")
        css = "".join(t.get_text() for t in s.find_all("style"))
        mq_classes = set(re.findall(r"\.(pa-[\w]+)\{", css))
        present = set(c for e in s.find_all(True) for c in e.get("class", []))
        ghost += sorted(mq_classes - present)
        contents += h.count("display:contents")
        for e in s.find_all(style=True):
            st = e["style"]
            m = re.search(r"grid-template-columns:\s*([^;!]+)", st)
            if m and "display:grid" in st.replace(" ", ""):
                cols = m.group(1)
                multi = ("repeat(" in cols and not re.search(r"repeat\(1,", cols)) or len(re.findall(r"minmax|fr\b|auto|px", cols)) > 1
                if multi and not any(c in mq_classes for c in e.get("class", [])):
                    nomq.append(cols[:60])
            par = e.parent
            if par is not None and par.get("style") and re.search(r"display:\s*(grid|flex)", par["style"]) and e.get_text(strip=True):
                if "min-width:0" not in st.replace(" ", ""): noshrink += 1
    r["grids_sin_mq"] = nomq; r["clases_fantasma"] = ghost; r["display:contents"] = contents; r["items_sin_min-width"] = noshrink
    r["nativos_sin_mobile"] = [w["widgetType"] for w in natives if w["widgetType"] in ("heading", "text-editor", "button") and not any(k.endswith("font_size_mobile") for k in w["settings"])]
    r["secciones_sin_padding_mobile"] = sum(1 for s in secs if "padding_mobile" not in s["settings"])
    ph = re.findall(r"placeholder[^\"]*\"", raw)
    r["src_no_wp"] = sorted(set(re.findall(r'(?:src|srcset|url)\W+"?(?!https://psicalmaelalma\.com)(img/[^"\\ ]+)', raw)))
    return r


tot = {}
for f in sorted(OUT.glob("*.json")):
    r = audit(f); print(f.name, json.dumps(r, ensure_ascii=False))
