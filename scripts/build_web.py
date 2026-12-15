"""Genera el sitio estático en web/ a partir de los templates, web/base.css y los datos.

Arquitectura de información (informe de rediseño, dic. 2026):
  Inicio      → index.html (portada)
  Explorar    → explorar.html (carreras, áreas, universidades, ficha, comparador, favoritos)
  Orientarse  → cuestionario.html, habilidades.html
  Postular    → rutas.html, simulador.html
  Proyectarse → oportunidades.html ("Más allá del título")

Los templates no traen <html>/<head>; aquí se envuelven en un documento completo.
Marcadores: __DATA__ (JSON), __NAV__ (encabezado común), __SUBNAV__ (pestañas de la sección), __BASE_CSS__ (sistema de diseño).
"""
import json, pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
web = root / "web"

PAGINAS = [  # (archivo, etiqueta, template, datos, sección)
    ("index.html", "Inicio", "inicio.template.html", "plataforma.json", "inicio"),
    ("explorar.html", "Explorar carreras", "explorar.template.html", "plataforma.json", "explorar"),
    ("cuestionario.html", "Cuestionario", "cuestionario.template.html", "plataforma.json", "orientarse"),
    ("habilidades.html", "Habilidades", "habilidades.template.html", "habilidades.json", "orientarse"),
    ("rutas.html", "Rutas de ingreso", "rutas.template.html", "planes_comunes.json", "postular"),
    ("simulador.html", "Simulador", "simulador.template.html", "plataforma.json", "postular"),
    ("oportunidades.html", "Más allá del título", "oportunidades.template.html", "oportunidades.json", "proyectarse"),
]
SECCIONES = [  # (id, etiqueta, página de entrada)
    ("inicio", "Inicio", "index.html"),
    ("explorar", "Explorar", "explorar.html"),
    ("orientarse", "Orientarse", "cuestionario.html"),
    ("postular", "Postular", "rutas.html"),
    ("proyectarse", "Proyectarse", "oportunidades.html"),
]
BASE_CSS = (web / "base.css").read_text(encoding="utf-8")
FUENTES = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
           '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
           '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@600;700&family=Inter:wght@400;500;600&display=swap">')
LOGO = ('<svg width="30" height="30" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#356AE6"/>'
        '<path d="M8 23c3-9 7-1 10-8s4-6 6-6" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>'
        '<circle cx="8" cy="23" r="2.4" fill="#fff"/><circle cx="24" cy="9" r="2.4" fill="#20A486" stroke="#fff" stroke-width="1.4"/></svg>')

def seccion_de(archivo):
    return next(p[4] for p in PAGINAS if p[0] == archivo)

def nav(actual):
    sec = seccion_de(actual)
    def cur(c): return ' aria-current="page"' if c else ""
    principal = "".join(
        f'<a href="{href}"{(" aria-current=\"page\"" if href == actual else " aria-current=\"true\"") if sid == sec else ""}>{lbl}</a>'
        for sid, lbl, href in SECCIONES)
    principal += f'<a class="cta" href="simulador.html"{cur(actual == "simulador.html")}>Simular puntaje</a>'
    grupos = ""
    for sid, lbl, _ in SECCIONES:
        pags = [p for p in PAGINAS if p[4] == sid]
        grupos += (f'<div class="grp"><div class="gl">{lbl}</div>'
                   + "".join(f'<a href="{a}"{cur(a == actual)}>{l}</a>' for a, l, _, _, _ in pags) + '</div>')
    return (f'<a class="skip" href="#main">Saltar al contenido</a>'
            f'<header class="site-header"><div class="in">'
            f'<a class="brand" href="index.html" aria-label="Plataforma Vocacional, inicio">{LOGO}<span><b>Plataforma Vocacional</b><span>Ingeniería y negocios · Santiago</span></span></a>'
            f'<nav class="mainnav" aria-label="Secciones">{principal}</nav>'
            f'<button class="menu-btn" type="button" aria-expanded="false" aria-controls="mnav">'
            f'<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>Menú</button>'
            f'</div><nav class="mobilenav" id="mnav" aria-label="Secciones" data-open="false">{grupos}</nav></header>'
            '<script>(()=>{const b=document.querySelector(".menu-btn"),m=document.getElementById("mnav");'
            'b.addEventListener("click",()=>{const o=b.getAttribute("aria-expanded")!=="true";b.setAttribute("aria-expanded",o);m.dataset.open=o;});'
            'document.addEventListener("keydown",e=>{if(e.key==="Escape"&&m.dataset.open==="true"){m.dataset.open="false";b.setAttribute("aria-expanded","false");b.focus();}});})();</script>')

def subnav(actual):
    sec = seccion_de(actual)
    pags = [p for p in PAGINAS if p[4] == sec]
    if len(pags) < 2:
        return ""
    lbl = next(l for s, l, _ in SECCIONES if s == sec)
    return (f'<nav class="subnav" aria-label="{lbl}"><span class="lbl">{lbl}</span>'
            + "".join(f'<a href="{a}"{" aria-current=\"page\"" if a == actual else ""}>{l}</a>' for a, l, _, _, _ in pags) + '</nav>')

def cuerpo(archivo, template, datos):
    data = json.loads((root / "data" / datos).read_text(encoding="utf-8"))
    t = (web / template).read_text(encoding="utf-8")
    return (t.replace("__BASE_CSS__", BASE_CSS).replace("__NAV__", nav(archivo)).replace("__SUBNAV__", subnav(archivo))
             .replace("__DATA__", json.dumps(data, ensure_ascii=False)))

def documento(body):
    head_bits = re.findall(r'^(?:<title>.*?</title>|<meta name="description"[^>]*>)\s*$', body, flags=re.M)
    for b in head_bits:
        body = body.replace(b, "", 1)
    body = re.sub(r'^<link [^>]*fonts\.googleapis[^>]*>\s*$', "", body, flags=re.M)
    body = re.sub(r'^<meta name="claude:[^>]*>\s*$', "", body, flags=re.M)
    return ('<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<meta name="theme-color" content="#142D4E">\n'
            + "\n".join(head_bits) + "\n" + FUENTES + '\n</head>\n<body>\n' + body.strip() + '\n</body>\n</html>\n')

if __name__ == "__main__":
    for archivo, _, template, datos, _ in PAGINAS:
        (web / archivo).write_text(documento(cuerpo(archivo, template, datos)), encoding="utf-8")
    (web / ".nojekyll").write_text("", encoding="utf-8")
    print("listas:", ", ".join(p[0] for p in PAGINAS))
