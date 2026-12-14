# Genera las páginas de la propuesta de Psicalma a partir de piezas comunes.
# Uso: python3 tools/build.py  (desde la raíz del repositorio)
import json
import re, pathlib

R = pathlib.Path(__file__).resolve().parent.parent
DOCTORALIA = "https://www.doctoralia.es/cristina-rosa-gil/psicologo/madrid"
WHATSAPP = "https://wa.me/34685012492"
FLECHA = '<svg viewBox="0 0 18 10" fill="none" stroke="currentColor" stroke-width="1.2"><path d="M0 5h16M12 1l4 4-4 4"/></svg>'

FUENTES = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
           '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
           '<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Pinyon+Script'
           '&family=Newsreader:ital,opsz,wght@0,6..72,300;0,6..72,400;0,6..72,500;1,6..72,300;1,6..72,400'
           '&family=DM+Sans:opsz,wght@9..40,300;9..40,400;9..40,500&display=swap" rel="stylesheet">')

MENU = [("index.html", "Inicio"), ("sobre-mi.html", "Sobre mí"), ("terapias.html", "Terapias"),
        ("cuentos-para-el-alma.html", "Cuentos para el alma"), ("preguntas-frecuentes.html", "Preguntas frecuentes"),
        ("contacto.html", "Contacto")]
SUB = [("terapia-online.html", "Terapia online"), ("terapia-presencial.html", "Terapia presencial"),
       ("tipos-de-terapia.html", "Tipos de terapia")]


def header(actual):
    items = []
    for href, txt in MENU:
        cur = ' aria-current="page"' if href == actual or (href == "terapias.html" and actual in [s[0] for s in SUB]) else ''
        if href == "terapias.html":
            sub = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == actual else ""}>{t}</a></li>' for h, t in SUB)
            items.append(f'<li class="con-sub"><a href="{href}"{cur}>{txt}</a><ul class="sub">{sub}</ul></li>')
        else:
            items.append(f'<li><a href="{href}"{cur}>{txt}</a></li>')
    return f'''<header>
  <div class="wrap bar">
    <a class="logo" href="index.html" aria-label="Psicalma el alma, inicio"><img src="img/emblema-rosa.png" alt="">Psicalma <i>el alma</i></a>
    <nav id="menu" aria-label="Principal">
      <ul>
        {"".join(items)}
      </ul>
    </nav>
    <a class="btn btn-p" href="{DOCTORALIA}">Reserva tu cita</a>
    <button class="menu-btn" id="menuBtn" aria-expanded="false" aria-controls="menu" aria-label="Abrir menú">
      <svg width="20" height="14" viewBox="0 0 20 14" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M0 1h20M0 7h20M0 13h20"/></svg>
    </button>
  </div>
</header>'''


FOOTER = f'''<footer>
  <div class="wrap">
    <div class="pie-grid">
      <div class="pie-logo"><img src="img/emblema-rosa.png" alt=""><div>Psicalma <i>el alma</i><small>Cristina Rosa Gil · Psicóloga</small></div></div>
      <div>
        <h4>¿Dónde estamos?</h4>
        <ul><li>Online</li><li>Próxima apertura presencial en Cáceres</li><li><a href="tel:+34685012492">685 01 24 92</a></li><li><a href="mailto:info@psicalmaelalma.com">info@psicalmaelalma.com</a></li></ul>
      </div>
      <div>
        <h4>Sígueme en redes</h4>
        <ul>
          <li><a href="https://www.instagram.com/psicalmaelalma/">Instagram</a></li>
          <li><a href="https://www.tiktok.com/@psicalmaelalma">TikTok</a></li>
          <li><a href="https://www.facebook.com/share/18LXpFDVHZ/">Facebook</a></li>
          <li><a href="http://linkedin.com/in/cristina-rosa-gil-aa5a49232">LinkedIn</a></li>
        </ul>
      </div>
      <div>
        <h4>Empieza aquí</h4>
        <ul>
          <li><a href="{DOCTORALIA}">Reserva tu cita aquí</a></li>
          <li><a href="{WHATSAPP}">WhatsApp</a></li>
          <li><a href="preguntas-frecuentes.html">Preguntas frecuentes</a></li>
        </ul>
      </div>
    </div>
    <div class="legal">
      <span>Psicalmaelalma · 2025 · Todos los derechos reservados.</span>
      <ul>
        <li><a href="https://psicalmaelalma.com/politica-de-privacidad-3/">Política de privacidad</a></li>
        <li><a href="https://psicalmaelalma.com/aviso-legal-3/">Aviso legal</a></li>
        <li><a href="https://psicalmaelalma.com/politica-de-cookies-2/">Política de cookies</a></li>
        <li><a href="https://psicalmaelalma.com/cumplimiento-normativo-rgpd/">Cumplimiento normativo (RGPD)</a></li>
      </ul>
    </div>
  </div>
</footer>'''


DOMINIO = "https://psicalmaelalma.com/"
# Mientras la web es una propuesta en GitHub Pages no debe indexarse (duplicaría la web actual).
# Al publicarla en el dominio definitivo: PROPUESTA = False y volver a generar.
PROPUESTA = True

NEGOCIO = {
  "@context": "https://schema.org",
  "@type": "Psychologist",
  "@id": DOMINIO + "#psicalma",
  "name": "Psicalma el alma · Cristina Rosa Gil",
  "description": "Psicóloga general sanitaria especializada en trauma y gestión emocional en adultos. Terapia online y próximamente presencial en Cáceres.",
  "url": DOMINIO,
  "image": DOMINIO + "img/cristina-terraza-hero.jpg",
  "logo": DOMINIO + "img/emblema-rosa.png",
  "telephone": "+34685012492",
  "email": "info@psicalmaelalma.com",
  "priceRange": "€€",
  "address": {"@type": "PostalAddress", "addressLocality": "Cáceres", "addressRegion": "Extremadura", "addressCountry": "ES"},
  "areaServed": [{"@type": "City", "name": "Cáceres"}, {"@type": "Country", "name": "España"}],
  "availableService": [{"@type": "MedicalTherapy", "name": n} for n in [
      "Terapia integradora", "Terapia EMDR informada en trauma y apego", "Terapia IFS (sistemas de familia interna)",
      "Terapia focalizada en la emoción", "Terapia basada en mindfulness", "Terapia psicológica online"]],
  "knowsAbout": ["Trauma", "Trauma complejo", "Trauma de apego", "Estrés postraumático", "Regulación emocional",
                 "Gestión emocional", "Heridas de la infancia", "Ansiedad", "Dependencia emocional", "Autoestima", "EMDR", "IFS"],
  "founder": {"@type": "Person", "name": "Cristina Rosa Gil", "jobTitle": "Psicóloga general sanitaria"},
  "sameAs": ["https://www.doctoralia.es/cristina-rosa-gil/psicologo/madrid"],
}


def seo_head(archivo, titulo, descripcion, datos=()):
    url = DOMINIO + ("" if archivo == "index.html" else archivo)
    ld = "".join('\n<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>" for d in datos)
    robots = '<meta name="robots" content="noindex, follow">' if PROPUESTA else '<meta name="robots" content="index, follow">'
    return f'''<title>{titulo}</title>
<meta name="description" content="{descripcion}">
{robots}
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_ES">
<meta property="og:site_name" content="Psicalma el alma">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descripcion}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMINIO}img/cristina-terraza-hero.jpg">
<link rel="icon" href="img/emblema-rosa.png">{ld}'''


def pagina(archivo, titulo, descripcion, cuerpo, datos=()):
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{seo_head(archivo, titulo, descripcion, datos)}
{FUENTES}
<link rel="stylesheet" href="css/estilo.css">
</head>
<body>

{header(archivo)}

<main>
{cuerpo}
</main>

{FOOTER}

<script src="js/web.js"></script>
</body>
</html>
'''


def cabecera(etiqueta, h1, intro_html, img, alt, pos="50% 35%", extra=""):
    return f'''  <section class="cab">
    <div class="wrap cab-grid">
      <div class="rev">
        <p class="etiqueta">{etiqueta}</p>
        <h1>{h1}</h1>
        {intro_html}
        {extra}
      </div>
      <div class="arco rev"><img src="{img}" alt="{alt}" style="object-position:{pos}"></div>
    </div>
  </section>'''


def botones(*pares):
    out = []
    for i, (txt, href) in enumerate(pares):
        cls = "btn-p" if i == 0 else "btn-s"
        out.append(f'<a class="btn {cls}" href="{href}">{txt}{" " + FLECHA if i == 0 else ""}</a>')
    return '<div class="acciones">' + "".join(out) + '</div>'


def lema(texto_html, img="img/umbral-pradera.jpg", alt="", boton=("Contacta conmigo", WHATSAPP), pos="55% 100%", duo=False):
    if duo:
        return f'''  <section class="lema-duo">
    <div class="foto"><img src="{img}" alt="{alt}" style="object-position:{pos}"></div>
    <div class="texto rev"><p>{texto_html}</p><a class="btn btn-p" href="{boton[1]}">{boton[0]}</a></div>
  </section>'''
    return f'''  <figure class="pradera">
    <img src="{img}" alt="{alt}" style="object-position:{pos}">
    <div class="lema rev"><p>{texto_html}</p><a class="btn btn-p" href="{boton[1]}">{boton[0]}</a></div>
  </figure>'''


# ---------- iconos ----------
IC = {
 "reloj": '<circle cx="15" cy="15" r="12"/><path d="M15 8v7l5 3"/>',
 "casa": '<path d="M4 14 15 5l11 9"/><path d="M7 12v13h16V12"/><path d="M13 25v-7h4v7"/>',
 "candado": '<rect x="7" y="13" width="16" height="12" rx="2"/><path d="M10 13V9a5 5 0 0 1 10 0v4"/>',
 "pantalla": '<rect x="4" y="6" width="22" height="14" rx="2"/><path d="M11 25h8M15 20v5"/>',
 "estrella": '<path d="m15 4 3.2 6.6 7.3 1-5.3 5.1 1.3 7.2L15 20.5l-6.5 3.4 1.3-7.2-5.3-5.1 7.3-1Z"/>',
 "camino": '<path d="M9 27c0-6 12-6 12-12S9 9 9 3"/><circle cx="21" cy="27" r="1.4"/><circle cx="9" cy="3" r="1.4"/>',
 "manos": '<path d="M5 19c3-1 5 0 7 2h5a2 2 0 0 0 0-4h-4"/><path d="M5 25l3-2h9l8-6a2 2 0 0 0-3-3l-5 3"/>',
 "puerta": '<path d="M7 27V5h16v22"/><path d="M4 27h22"/><circle cx="19" cy="16" r="1"/>',
 "calendario": '<rect x="5" y="7" width="20" height="18" rx="2"/><path d="M5 12h20M10 4v5M20 4v5"/>',
 "caja": '<path d="M4 10 15 5l11 5-11 5Z"/><path d="M4 10v11l11 5 11-5V10"/><path d="M15 15v11"/>',
 "silencio": '<path d="M5 12h5l6-5v16l-6-5H5Z"/><path d="m21 12 5 6M26 12l-5 6"/>',
 "ola": '<path d="M3 17c3-4 6-4 9 0s6 4 9 0 4-3 6-2"/><path d="M3 11c3-4 6-4 9 0s6 4 9 0"/>',
}
def icono(n):
    return f'<div class="circulo"><svg viewBox="0 0 30 30" fill="none" stroke="currentColor" stroke-width="1.1">{IC[n]}</svg></div>'


def ventajas(lista):
    return '<div class="ventajas">' + "".join(
        f'<article class="ventaja rev">{icono(i)}<h3>{t}</h3>{"".join(f"<p>{p}</p>" for p in ps)}</article>' for i, t, ps in lista) + '</div>'


def precios(lista, titulo):
    cards = []
    for nombre, dur, detalle, precio, unidad, destacado in lista:
        cards.append(f'''<article class="precio rev{' destacado' if destacado else ''}">
          <p class="etiqueta">{nombre}</p>
          <p class="cifra">{precio}<span>{unidad}</span></p>
          <p class="dur">Duración: {dur}</p>
          {f'<p class="detalle">{detalle}</p>' if detalle else ''}
          <a class="btn {'btn-p' if destacado else 'btn-s'}" href="{DOCTORALIA}">Reserva aquí tu sesión</a>
        </article>''')
    return f'''  <section class="band azul" id="precios">
    <div class="wrap">
      <div class="cabeza"><h2 class="rev">{titulo}</h2><p class="nota">Bonos de sesiones para facilitar el pago.</p></div>
      <div class="precios">{"".join(cards)}</div>
    </div>
  </section>'''


AYUDA_TIPOS = ["Ansiedad, nervios, miedos y fobias", "Baja autoestima y amor propio",
               "Depresión, sensación de vacío y bajo estado de ánimo", "Duelo",
               "Miedo al rechazo, abandono, humillación, traición…", "Trauma (TEPT, abusos, disociación…)",
               "Gestión y regulación emocional", "Crisis vitales", "Crecimiento personal",
               "Relación con la comida e imagen corporal", "Apego: relaciones con pareja, familia y/o amigos",
               "Límites y comunicación asertiva: aprende a decir «no»", "Problemas laborales",
               "Pensamientos o comportamientos suicidas", "Dependencia emocional"]
AYUDA_TERAPIAS = ["Ansiedad, miedos y fobias", "Baja autoestima", "Depresión, vacío y bajo estado de ánimo", "Duelo",
                  "Trauma y apego (TEPT, abusos, heridas emocionales, disociación…)", "Gestión y regulación emocional",
                  "Crisis vitales", "Crecimiento personal", "Relación con la comida y el cuerpo",
                  "Relaciones con pareja, familia y/o amigos", "Límites y comunicación asertiva", "Problemas laborales",
                  "Pensamientos o comportamientos suicidas", "Dependencia emocional"]


def en_que_ayudo(lista, fondo="blanco"):
    return f'''  <section class="band {fondo}">
    <div class="wrap">
      <div class="cabeza"><h2 class="rev">¿En qué te puedo ayudar?</h2><p class="nota">Cada historia es única: lo vemos juntas, a tu ritmo.</p></div>
      <ul class="chips rev">{"".join(f"<li>{x}</li>" for x in lista)}</ul>
      <div class="centro">{botones(("Contacta conmigo", WHATSAPP))}</div>
    </div>
  </section>'''


TERAPIA_INTRO = '''<p class="lead">La terapia psicológica es mucho más que llenar una caja con recursos o herramientas que pueda utilizarse en según qué ocasión…</p>'''
TERAPIA_TEXTO = '''<p>Hacer terapia consiste en adentrarse en un camino de autodescubrimiento en el que aprenderás, no solo el por qué o qué es lo que te ha llevado a acabar en este punto de necesidad de cambio, sino poder llegar a integrar nuevos patrones y aprendizajes que se ajusten más a la persona en la que te estás convirtiendo o en la persona que quieres llegar a ser.</p>
          <p>Para poder conseguir esto, es primordial tener en cuenta que cada persona cuenta con una situación, historia y complejidad única que debe ser entendida y respetada en todo momento.</p>'''


def bloque_texto(etiqueta, h2, html, img, alt, invertido=False, fondo="blanco", pos="50% 40%"):
    return f'''  <section class="band {fondo}">
    <div class="wrap duo{' invertido' if invertido else ''}">
      <div class="arco rev"><img src="{img}" alt="{alt}" style="object-position:{pos}"></div>
      <div class="rev">
        <p class="etiqueta">{etiqueta}</p>
        <h2>{h2}</h2>
        <div class="texto-largo">{html}</div>
      </div>
    </div>
  </section>'''


IC.update({
 "integradora": '<circle cx="11" cy="13" r="7"/><circle cx="19" cy="13" r="7"/><circle cx="15" cy="20" r="7"/>',
 "emdr": '<path d="M3 15c3-5 7-8 12-8s9 3 12 8c-3 5-7 8-12 8s-9-3-12-8Z"/><circle cx="15" cy="15" r="3.5"/><path d="M5 26h4M21 26h4M7 24l-2 2 2 2M23 24l2 2-2 2"/>',
 "ifs": '<circle cx="15" cy="7" r="3"/><circle cx="7" cy="18" r="3"/><circle cx="23" cy="18" r="3"/><path d="M13 9.5 9 15.5M17 9.5l4 6M10 18h10"/><circle cx="15" cy="15" r="13" stroke-dasharray="2 3"/>',
 "corazon": '<path d="M15 26C7 19.5 3 15 3 9.5a6 6 0 0 1 12-1.5 6 6 0 0 1 12 1.5C27 15 23 19.5 15 26Z"/><path d="M9 14h3l2-3 2 6 2-3h3"/>',
 "loto": '<path d="M15 24c-3-3-4-7-0-14 4 7 3 11 0 14Z"/><path d="M15 24c-5 0-9-3-10-8 5 0 8 2 10 8Z"/><path d="M15 24c5 0 9-3 10-8-5 0-8 2-10 8Z"/><path d="M5 27h20"/>',
})
TIPO_SUB = {
 "terapia-integradora": "Psicoterapia integradora para adultos",
 "emdr": "Tratamiento del trauma y el estrés postraumático",
 "ifs": "Sistemas de familia interna y niña interior",
 "emocion": "Regulación y gestión emocional",
 "mindfulness": "Conexión con el cuerpo y las emociones",
}
TIPO_ICONO = {"terapia-integradora": "integradora", "emdr": "emdr", "ifs": "ifs", "emocion": "corazon", "mindfulness": "loto"}

TIPOS = [
 ("Terapia integradora", "terapia-integradora", [
   "La terapia integradora busca combinar diferentes enfoques, técnicas y modelos de terapia psicológica (cognitivo-conductual, tercera generación, humanista, psicoanálisis…), de tal forma que pueda adaptarse más y mejor a las necesidades específicas de cada persona que viene a consulta.",
   "De esta forma, buscamos abordar tu situación teniendo en cuenta tu historia (heridas, traumas, problemas de apegos, vínculos, relaciones, dificultades de gestión emocional…) y tu propio ser como un todo (pensamiento, conducta, emoción) para poder enfocarlo de la forma más completa posible entendiendo la singularidad y complejidad de cada historia."]),
 ("Terapia EMDR informada en trauma y apego", "emdr", [
   "Permite sanar recuerdos traumáticos reduciendo el dolor mediante la utilización de estimulación bilateral.",
   "Utilizando esta técnica, teniendo en cuenta el trauma y estilo de apego, buscamos sanar heridas traumáticas (rechazo, humillación, abandono físico o emocional…) relacionadas con experiencias infantiles en vínculos familiares, centrándonos especialmente en cómo estas dificultades pudieron afectar en tu vida, desarrollo emocional y capacidad de crear relaciones saludables."]),
 ("Terapia IFS", "ifs", [
   "¿Alguna vez has sentido que una o varias partes de ti te impiden conseguir lo que tanto deseas?",
   "Este enfoque entiende que dentro de todos nosotrxs existen diferentes partes que quedaron ancladas en diferentes momentos de nuestra vida y que, a día de hoy, tienen más presencia en nuestro día a día de lo que podríamos imaginar. Estas partes pueden relacionarse como si de una familia se tratase, teniendo cada una sus propias emociones, pensamientos y comportamientos.",
   "Poder trabajar desde este enfoque, nos permite restaurar tu equilibrio interno e integrar todas esas partes de forma saludable y cooperativa que te permita vivir una vida más alineada con tus necesidades y emociones."]),
 ("Terapia focalizada en la emoción", "emocion", [
   "¿Realmente conoces tus emociones?",
   "Desde esta forma de hacer terapia, entendemos que las emociones están en la base de cualquier problema psicológico: ocurre algo que tiene un impacto emocional en ti que de alguna forma no has podido, sabido o querido procesar en su momento. Esto hace que la emoción se vuelva más frecuente e intensa y, cuando seguimos ignorando esta llamada en el tiempo, aparecen lo que llamamos síntomas o problemas psicológicos (ansiedad, depresión, adicciones…).",
   "Poder aprender a identificar emociones te ayuda a entender el mensaje para, posteriormente, regularlas y gestionarlas de forma acorde con la situación y mejorar tu calidad de vida, viviendo de forma más tranquila y segura."]),
 ("Terapia basada en mindfulness", "mindfulness", [
   "El mindfulness o atención plena, te ayuda a parar, a apagar el piloto automático y a vivir. Se trata de estar en el «aquí y ahora», sin distracciones ni preocupaciones sobre el pasado o el futuro.",
   "Poder aprender a observar tus pensamientos, emociones y sensaciones físicas, sin juzgar ni intentar cambiar lo que estás experimentando, te permite aceptar lo que está pasando en lugar de evitarlo o reprimirlo, pudiendo darle el espacio necesario para sanar y seguir adelante.",
   "Cuando entiendo que esto es algo que me pasa y no algo que soy, aumenta la sensación de control interno."]),
]


def lista_tipos():
    filas = []
    for i, (t, ancla, ps) in enumerate(TIPOS):
        filas.append(f'''<article class="tipo rev" id="{ancla}">
          <div class="tipo-cab">{icono(TIPO_ICONO[ancla])}<div><h2 class="tipo-t">{t}</h2><p class="tipo-sub">{TIPO_SUB[ancla]}</p></div></div>
          <div>{"".join(f"<p>{p}</p>" for p in ps)}
          <a class="enlace" href="{DOCTORALIA}">Reserva aquí tu sesión {FLECHA}</a></div>
        </article>''')
    return '<div class="tipos">' + "".join(filas) + '</div>'


# ---------- páginas ----------
def p_sobre_mi():
    estudios = [("Grado en Psicología", "Universidad de Salamanca, Salamanca"),
                ("Máster en Psicología General Sanitaria", "Universidad Europea de Madrid, Madrid"),
                ("Máster en Intervención Psicológica en Trauma", "Asociación Española de Psicología Sanitaria (AEPSIS)"),
                ("EMDR nivel I", "Instituto Español de EMDR"),
                ("Experto en Mindfulness", "Universidad a Distancia de Madrid (UDIMA)"),
                ("Fundamentals of Neuroscience", "Harvard University"),
                ("Máster propio de actualización en intervención psicológica y salud mental", "Universidad a Distancia de Madrid (UDIMA)"),
                ("Experto en Inteligencia Emocional", "Asociación Española de Psicología Sanitaria (AEPSIS)"),
                ("Intervención Sistémica Interna (IFS)", "ATENEA, Centro de Terapia y Formación Sistémica")]
    c = cabecera("Psicóloga sanitaria en Cáceres y online", "Sobre mí…",
                 '<p class="lead">Desde muy pequeña, mi curiosidad me ha llevado siempre a querer obtener respuestas sobre cómo funciona el mundo.</p>'
                 '<p>Esto, unido a la satisfacción que sentía al ayudar y cuidar de las personas, crearon el cóctel perfecto para que a mis 16 años encontrara mi camino: «Mamá, quiero ser psicóloga».</p>',
                 "img/cristina-torre.jpg", "Cristina Rosa Gil sentada en el campo junto a una pequeña torre encalada", "44% 40%",
                 botones(("Reserva aquí tu cita", DOCTORALIA)))
    historia = '''<p>Esta pasión y vocación no hizo más que crecer en el tiempo cuanto más iba descubriendo sobre cómo las emociones, los vínculos, los pensamientos y las conductas, entre otros, van forjando poco a poco las almas de todas y cada una de las personas que habitan este mundo.</p>
          <p>Todo este conocimiento, y mi propio camino de autodescubrimiento y crecimiento personal, me ayudan no solo a acompañarte de la forma más integral posible, sino a entenderte de persona a persona, pues en mi consulta no utilizo nada que no haya probado antes por mí misma para asegurarme de que recibes la mejor atención, herramientas y cuidado posibles.</p>
          <p>Además, mi formación es continuada y variada porque me encanta seguir aprendiendo y conociendo nuevas formas en las que poder ayudarte más y mejor. Aun así, me gusta poner mucho énfasis en la gestión y regulación emocional, ya que creo que es la base de cualquier problema psicológico: una situación genera un impacto emocional que no se ha podido procesar y, en consecuencia, surgen uno o varios síntomas (depresión, ansiedad, trauma, adicciones…) que condicionan tu calidad de vida.</p>'''
    enfoque = f'''<p>Para mí, es vital no solo conocer, sino entender tu dolor, por eso no me siento cómoda haciendo una terapia en la que solo te entregue un montón de tiritas o herramientas. Si decides iniciar este proceso conmigo, te ofrezco mi mano para ser tu guía y que exploremos juntxs, con mucho respeto, cariño y curiosidad, aunque también con mucha determinación, ese camino tan importante como es tu propia vida.</p>
          <p>Como sé que muchas veces es complicado encontrar esos momentitos para dedicarnos a nosotrxs mismxs, decidí optar por la terapia online, porque con todas las complicaciones que aparecen en nuestro día a día, quiero que este sea un momento diferente. Un momento de desconexión del mundo y reconexión con tu esencia, un momento donde poder ser y estar, un momento para dejar de sobrevivir y empezar a vivir.</p>
          <p class="destacado-frase">Un momento para ti.</p>
          {botones(("Reserva aquí tu cita", DOCTORALIA))}'''
    est = "".join(f'<li class="rev"><h3>{t}</h3><p>{c}</p></li>' for t, c in estudios)
    cuerpo = "\n".join([
        c,
        bloque_texto("Mi camino", "Una vocación que no ha dejado de crecer.", historia, "img/cristina-banco.jpg", "Cristina leyendo un libro en un banco junto al agua", fondo="blanco", pos="40% 40%"),
        lema("Dejar de sobrevivir y <i>empezar a vivir.</i>", img="img/cristina-puente.jpg", alt="Cristina sonriendo junto a un puente de piedra en el campo", boton=("Reserva aquí tu cita", DOCTORALIA), pos="30% 50%", duo=True),
        bloque_texto("Mi enfoque", "Mi enfoque…", enfoque, "img/cristina-sombrero.jpg", "Cristina sonriendo tras un sombrero de paja", invertido=True, fondo="papel"),
        f'''  <section class="band azul">
    <div class="wrap">
      <div class="cabeza"><h2 class="rev">Educación</h2><p class="nota">Una formación continuada y variada.</p></div>
      <ol class="estudios">{est}</ol>
      <div class="centro">{botones(("Reserva aquí tu cita", DOCTORALIA))}</div>
    </div>
  </section>'''])
    return pagina("sobre-mi.html", "Cristina Rosa Gil, psicóloga especialista en trauma | Psicalma el alma",
                  "Cristina Rosa Gil, psicóloga general sanitaria especializada en trauma y gestión emocional en adultos. Formación en EMDR, IFS, trauma y mindfulness. Online y en Cáceres.", cuerpo, datos=[NEGOCIO])


def p_terapias():
    c = cabecera("Terapia psicológica para adultos", "¿Qué es la terapia psicológica?", TERAPIA_INTRO + TERAPIA_TEXTO.replace("\n          ", "")
                 + '<p>En la terapia psicológica online, se tiene en cuenta esto y se adapta a tus necesidades y ritmo de vida para facilitar todo el proceso.</p>',
                 "img/cristina-lago-sonrisa.jpg", "Cristina sonriendo junto a un embalse", "48% 35%",
                 botones(("Contacta conmigo", WHATSAPP)))
    tarjetas = [("terapia-online.html", "img/terapia-online.jpg", "Portátil junto a una ventana con vistas al campo", "Desde casa", "Terapia online", "Flexibilidad, comodidad y confidencialidad sin moverte de casa."),
                ("terapia-presencial.html", "img/sala-terapia.jpg", "Sala luminosa con dos sillones", "Cara a cara", "Terapia presencial", "Un espacio seguro y libre de distracciones. Próxima apertura en Cáceres."),
                ("tipos-de-terapia.html", "img/ventana-calma.jpg", "Mujer mirando por una ventana luminosa", "Enfoques", "Tipos de terapia", "Integradora, EMDR, IFS, focalizada en la emoción y mindfulness.")]
    cards = "".join(f'''<a class="modo enlace-tarjeta rev" href="{h}"><img src="{i}" alt="{a}"><div class="cuerpo"><p class="etiqueta">{e}</p><h3>{t}</h3><p>{d}</p><span class="enlace">Saber más {FLECHA}</span></div></a>''' for h, i, a, e, t, d in tarjetas)
    tipos_resumen = "".join(f'<li><a href="tipos-de-terapia.html#{an}">{t}</a></li>' for t, an, _ in TIPOS)
    cuerpo = "\n".join([
        c,
        f'''  <section class="band blanco">
    <div class="wrap">
      <div class="cabeza"><h2 class="rev">¿Qué tipo de terapia se adapta más a ti?</h2><p class="nota">Elige desde dónde empezar.</p></div>
      <div class="tres">{cards}</div>
    </div>
  </section>''',
        f'''  <section class="band papel">
    <div class="wrap duo">
      <div class="rev"><p class="etiqueta">Enfoques de trabajo</p><h2>Una terapia a tu medida.</h2>
        <p style="margin-top:18px">Combino diferentes enfoques para adaptarme a tu historia y a tu momento:</p>
        <ul class="lista-hoja">{tipos_resumen}</ul>
        {botones(("Ver tipos de terapia", "tipos-de-terapia.html"))}</div>
      <div class="arco rev"><img src="img/cristina-zarzas.jpg" alt="Cristina acariciando unas zarzas en un camino de campo" style="object-position:48% 40%"></div>
    </div>
  </section>''',
        en_que_ayudo(AYUDA_TERAPIAS, "azul"),
        lema("Porque <i>(p)si calma el alma,</i> es tu sitio.", img="img/cristina-lago-mirando.jpg", alt="Cristina mirando el agua junto a un embalse", pos="45% 50%", duo=True)])
    return pagina("terapias.html", "Terapia psicológica para adultos en Cáceres y online | Psicalma el alma",
                  "Psicoterapia integradora para adultos online y en Cáceres: trauma, heridas de la infancia, ansiedad, regulación emocional y autoestima, con EMDR, IFS y terapia focalizada en la emoción.", cuerpo, datos=[NEGOCIO])


def p_online():
    c = cabecera("Psicóloga online para adultos", "¿Qué es la terapia psicológica online?", TERAPIA_INTRO + TERAPIA_TEXTO.replace("\n          ", "")
                 + '<p>En la terapia psicológica online, se tiene en cuenta esto y se adapta a tus necesidades y ritmo de vida para facilitar todo el proceso.</p>',
                 "img/terapia-online.jpg", "Portátil sobre una mesa de madera junto a una ventana", "40% 50%",
                 botones(("Reserva tu cita aquí", DOCTORALIA), ("Contacta conmigo", WHATSAPP)))
    v = ventajas([
        ("reloj", "Flexibilidad", ["Elige el momento que mejor se adapte a tu agenda."]),
        ("casa", "Comodidad", ["Desde tu casa, sin desplazamientos ni complicaciones."]),
        ("candado", "Confidencialidad", ["Sesiones seguras y privadas."]),
        ("pantalla", "Accesibilidad", ["Solo necesitas un dispositivo con acceso a internet (ordenador, móvil, tablet).", "Es una opción muy adecuada en casos de personas con movilidad reducida, personas que no puedan salir mucho de casa, personas que no tengan mucho tiempo para invertir en desplazamientos o personas a las que la propia intensidad emocional se lo impida."]),
        ("estrella", "Efectividad", ["Numerosas investigaciones han demostrado que la terapia online es igual de efectiva que la terapia presencial."]),
        ("camino", "Continuidad del tratamiento", ["Da igual si surgen situaciones complicadas como mudanzas, viajes, enfermedad o confinamiento, gracias a la terapia online esta puede continuar con normalidad y sin necesidad de cambiar de terapeuta, facilitando que el proceso no se interrumpa."])])
    pr = precios([("Primera sesión informativa", "30 minutos", "", "30 €", "", False),
                  ("Sesión única", "50 minutos", "", "60 €", "", True),
                  ("Bono 3 sesiones", "50 minutos", "3 sesiones: 165 € (55 € sesión)", "55 €", "/sesión", False),
                  ("Bono 6 sesiones", "50 minutos", "6 sesiones: 300 € (50 € sesión)", "50 €", "/sesión", False)], "Precios terapia online")
    cuerpo = "\n".join([c, f'''  <section class="band blanco">
    <div class="wrap">
      <div class="cabeza"><h2 class="rev">¿Por qué terapia online?</h2><p class="nota">Un momento íntimo para ti, sin reorganizar tu día.</p></div>
      {v}
      <div class="centro">{botones(("Contacta conmigo", WHATSAPP))}</div>
    </div>
  </section>''', pr, lema("Un momento <i>para ti.</i>", img="img/cristina-lago-sonrisa.jpg", alt="Cristina sonriendo junto a un embalse", boton=("Reserva tu cita aquí", DOCTORALIA), pos="50% 50%", duo=True)])
    return pagina("terapia-online.html", "Psicóloga online: terapia para adultos | Psicalma el alma",
                  "Terapia psicológica online para adultos con Cristina Rosa Gil, psicóloga especialista en trauma y gestión emocional: flexibilidad, comodidad y confidencialidad. Precios y bonos.", cuerpo, datos=[NEGOCIO])


def p_presencial():
    c = cabecera("Psicóloga en Cáceres · Terapia presencial", "¿Qué es la terapia psicológica presencial?", TERAPIA_INTRO + TERAPIA_TEXTO.replace("\n          ", "")
                 + '<p>En la terapia psicológica presencial, te ofrezco un espacio seguro y libre de distracciones en el que puedas sentir y mostrarte tal cual eres sin miedo al juicio o a ser escuchado por alguien no deseado.</p>',
                 "img/sala-terapia.jpg", "Sala luminosa con dos sillones blancos y ramas de olivo", "45% 50%",
                 '<p class="aviso">Próxima apertura en Cáceres.</p>' + botones(("Reserva tu cita aquí", DOCTORALIA), ("Contacta conmigo", WHATSAPP)))
    v = ventajas([
        ("manos", "Conexión humana directa", ["El lenguaje no verbal (expresiones faciales, postura, tono de voz) puede interpretarse con mayor precisión.", "El terapeuta puede notar señales sutiles en tiempo real, lo que puede permitir intervenciones más eficaces y ajustadas a lo que estás expresando."]),
        ("puerta", "Entorno controlado", ["Asistir al centro brinda un espacio seguro, neutro y confidencial, lo cual puede facilitar la apertura emocional.", "Estar fuera del entorno cotidiano puede ayudar a tomar distancia de los problemas, lo que hará más fácil poder abordarlos."]),
        ("calendario", "Estructura y rutina", ["Acudir regularmente al centro crea una rutina que fomenta la responsabilidad y el compromiso con el proceso terapéutico."]),
        ("caja", "Acceso a recursos en el centro", ["A veces utilizo técnicas que requieren herramientas o materiales físicos disponibles solo en sesiones presenciales (por ejemplo, tests proyectivos o dinámicas con objetos, entre otros)."]),
        ("silencio", "Menor distracción", ["Al estar en un espacio dedicado exclusivamente a la terapia, se reduce la posibilidad de distracciones del entorno (ruidos, notificaciones, interrupciones domésticas)."]),
        ("ola", "Terapia más fluida", ["Las sesiones se realizan sin problemas de red, interferencias, problemas con la cámara, sonido…"])])
    pr = precios([("Primera sesión informativa", "30 minutos", "", "35 €", "", False),
                  ("Sesión única", "50 minutos", "", "70 €", "", True),
                  ("Bono 3 sesiones", "50 minutos", "3 sesiones: 195 € (65 € sesión)", "65 €", "/sesión", False),
                  ("Bono 6 sesiones", "50 minutos", "6 sesiones: 360 € (60 € sesión)", "60 €", "/sesión", False)], "Precios terapia presencial")
    cuerpo = "\n".join([c, f'''  <section class="band blanco">
    <div class="wrap">
      <div class="cabeza"><h2 class="rev">¿Por qué terapia presencial?</h2><p class="nota">Un espacio seguro para mostrarte tal cual eres.</p></div>
      {v}
      <div class="centro">{botones(("Contacta conmigo", WHATSAPP))}</div>
    </div>
  </section>''', pr, datos_contacto("blanco")])
    return pagina("terapia-presencial.html", "Psicóloga en Cáceres: terapia presencial para adultos | Psicalma el alma",
                  "Psicóloga en Cáceres para adultos: terapia presencial de trauma y gestión emocional con Cristina Rosa Gil (próxima apertura). Ventajas, precios y bonos de sesiones.", cuerpo, datos=[NEGOCIO])


def datos_contacto(fondo="papel"):
    return f'''  <section class="band {fondo}">
    <div class="wrap">
      <div class="datos">
        <div class="dato rev">{icono("pantalla")}<h3>Teléfono</h3><p><a href="tel:+34685012492">685 01 24 92</a></p></div>
        <div class="dato rev">{icono("candado")}<h3>Correo electrónico</h3><p><a href="mailto:info@psicalmaelalma.com">info@psicalmaelalma.com</a></p></div>
        <div class="dato rev">{icono("casa")}<h3>¿Dónde estamos?</h3><p>Online · Próxima apertura en Cáceres</p></div>
      </div>
    </div>
  </section>'''


def p_tipos():
    c = cabecera("EMDR, IFS y terapia integradora en Cáceres y online", "¿Qué tipo de terapia se adapta más a ti?",
                 '<p class="lead">Cada persona cuenta con una situación, historia y complejidad única que debe ser entendida y respetada en todo momento.</p>'
                 '<p>Por eso combino diferentes enfoques para adaptarme a lo que necesitas.</p>',
                 "img/cristina-pilar.jpg", "Cristina apoyada en un pilar de ladrillo en un patio de piedra", "50% 30%",
                 botones(("Reserva aquí tu sesión", DOCTORALIA), ("Contacta conmigo", WHATSAPP)))
    cuerpo = "\n".join([c, f'''  <section class="band blanco">
    <div class="wrap">
      {lista_tipos()}
    </div>
  </section>''', lema("Porque <i>(p)si calma el alma,</i> es tu sitio.", img="img/cristina-zarzas.jpg", alt="Cristina acariciando unas zarzas en un camino de campo", pos="52% 50%", duo=True),
        en_que_ayudo(AYUDA_TIPOS, "azul")])
    return pagina("tipos-de-terapia.html", "Terapia EMDR, IFS y terapia integradora en Cáceres | Psicalma el alma",
                  "Terapia EMDR para el trauma, IFS (sistemas de familia interna) y niña interior, terapia focalizada en la emoción, mindfulness y psicoterapia integradora para adultos en Cáceres y online.", cuerpo, datos=[NEGOCIO])


CUENTOS = [
 ("«Elígeme»: una historia sobre el amor propio", "https://psicalmaelalma.com/eligeme-una-historia-sobre-el-amor-propio/", "18 dic 2025", "eligeme",
  "«Me paso la vida esperando a que me elijan y se me olvida elegirme a mí.» ¿Te suena? ¿Crees que se puede amar desde el amor propio?"),
 ("Fortaleza, qué gran debilidad", "https://psicalmaelalma.com/fortaleza-esa-gran-debilidad/", "29 jun 2025", "fortaleza",
  "«Sé fuerte, puede con todo, que no te vean flojear.» Si crees que ser fuerte es tu mayor fortaleza, prueba otra vez, quizá estés ante tu mayor debilidad y no lo sepas."),
 ("Comida, divino tesoro", "https://psicalmaelalma.com/comida-divino-tesoro/", "25 mar 2025", "comida",
  "Comer para no sentir, comer para no sufrir, comer para poder huir… Si te suena, esta historia es para ti."),
 ("«No pasarás»: el muro", "https://psicalmaelalma.com/no-pasaras-el-muro/", "24 feb 2025", "muro",
  "¿Alguna vez has sentido que algo bloquea tu vida e impide que puedas seguir avanzando en la dirección que tanto deseas? Quizá tengas el muro."),
 ("(no) Estoy bien", "https://psicalmaelalma.com/no-estoy-bien/", "21 ene 2025", "no-estoy-bien",
  "Una historia para cada una de esas personas que piensan que hay algo malo en ellas."),
 ("La vida es sueño y los sueños, ¿sueños son?", "https://psicalmaelalma.com/la-vida-es-sueno-y-los-suenos-suenos-son/", "20 ene 2025", "sueno",
  "La vida que tienes, ¿es la que quieres o la que se supone que deberías tener?"),
 ("Vivió por y para los demás", "https://psicalmaelalma.com/psicalmaelalma-vivio-por-y-para-los-demas/", "9 dic 2024", "demas",
  "Crónicas de una persona que perdió su voz al intentar dársela al resto. ¿Alguna vez te has sentido tan pequeñx que parece que no existes?"),
]


def p_cuentos():
    c = cabecera("Cuentos para el alma", "Bienvenidx a tu lugar seguro.",
                 '<p class="lead">Cuentos para el Alma es un espacio de relatos protagonizados por Alma.</p>'
                 '<p>Estarán inspirados en historias y reflexiones producidas en terapia, pero también en mi propio aprendizaje personal.</p>'
                 '<p>De esta forma, cada historia respeta el anonimato de sus fuentes y busca invitarte a reflexionar, filosofar y descubrir nuevas perspectivas sobre diferentes situaciones que envuelven emociones complicadas.</p>',
                 "img/cristina-lago-libro.jpg", "Cristina leyendo un libro junto a un lago", "50% 40%")
    primero, resto = CUENTOS[0], CUENTOS[1:]
    t, h, f, img, ex = primero
    dest = f'''<a class="cuento-destacado rev" href="{h}"><img src="img/cuentos/{img}.jpg" alt=""><div><p class="etiqueta">Último cuento · {f}</p><h3>{t}</h3><p>{ex}</p><span class="enlace">Leer el cuento {FLECHA}</span></div></a>'''
    grid = "".join(f'''<a class="cuento rev" href="{h}"><img src="img/cuentos/{img}.jpg" alt=""><div class="cuerpo"><p class="etiqueta">{f}</p><h3>{t}</h3><p>{ex}</p><span class="enlace">Leer {FLECHA}</span></div></a>''' for t, h, f, img, ex in resto)
    cuerpo = "\n".join([c, f'''  <section class="band blanco">
    <div class="wrap">
      <div class="cabeza"><h2 class="rev">Entradas más recientes</h2><p class="nota">Historias de Alma para mirar dentro.</p></div>
      {dest}
      <div class="cuentos">{grid}</div>
    </div>
  </section>''', lema("Porque <i>(p)si calma el alma,</i> es tu sitio.")])
    return pagina("cuentos-para-el-alma.html", "Cuentos para el alma | Psicalma el alma",
                  "Cuentos para el Alma: relatos sobre heridas de la infancia, amor propio, dependencia emocional y bloqueo emocional, inspirados en historias de terapia.", cuerpo)


FAQ = [
 ("¿Cómo podré conectarme a las sesiones online?", ["Una vez agendada la primera sesión, recibirás un enlace de Google Meet vía WhatsApp. Este enlace es el que utilizaremos siempre así que ¡guárdalo bien!"]),
 ("¿Qué plataformas se utilizarán para las sesiones online?", ["Para las sesiones online siempre utilizaremos el mismo enlace de Google Meet para asegurar la confidencialidad y la privacidad de las mismas."]),
 ("¿Qué necesito para las sesiones online?", ["Escoger un lugar tranquilo en el que no te molesten y en el que te sientas cómodx y segurx, un momento en el que no vayas con prisas, buena conexión a internet, un aparato desde el que conectarte (ordenador, teléfono, tablet…), papel, lápiz y muchas ganas de querer trabajar en ti mismx."]),
 ("¿Y si necesito cancelar o reprogramar las sesiones?", ["Si cancelas o reprogramas la sesión con un mínimo de 24 horas o de forma justificada, reagendaríamos la sesión sin ningún problema y, así, podríamos ceder ese hueco a otra persona que pudiera necesitarlo. En caso contrario, la sesión se daría por realizada y se cobraría el importe íntegro de la misma."]),
 ("¿Es igual de efectiva la terapia online que la presencial?", ["Numerosos estudios han demostrado que la terapia online, cuando se implementa de manera adecuada y por profesionales cualificados, es tan efectiva como la terapia presencial para una amplia gama de trastornos psicológicos, manteniendo incluso el mismo impacto en la relación terapéutica. La terapia online cuenta, además, con numerosos beneficios con los que no cuenta la terapia presencial:",
   "<ul><li>Mayor accesibilidad y continuidad al romper barreras geográficas.</li><li>Reducción del estigma al tener lugar en un entorno más privado y cómodo, como es el propio hogar, lo que puede facilitar la apertura y el compromiso con el proceso terapéutico al no tener que preocuparse por ser visto acudiendo a un centro presencial.</li><li>Tecnología, herramientas de apoyo y recursos de más fácil y rápido acceso durante las sesiones. Estas herramientas pueden enriquecer el proceso terapéutico, facilitando la práctica y la integración de nuevas habilidades en la vida diaria del paciente.</li><li>Beneficios psicológicos del entorno familiar y cómodo que ayuda a relajarse y a sentirse más segurxs, lo que mejora la efectividad de las sesiones. Estar en su propio espacio puede disminuir la ansiedad asociada con el entorno de una sala de espera o la tensión de viajar hasta el consultorio, permitiendo que el paciente se enfoque mejor en la terapia.</li></ul>"]),
 ("¿Cuánto duran las sesiones?", ["La primera sesión informativa tiene una duración de 30 minutos, el resto tendrán siempre una duración de 50 minutos."]),
 ("¿Cuánto cuestan?", ["En Psicalma el alma utilizamos bonos de sesiones para facilitar el pago a las personas que no podrían permitírselo de otra manera.", "El precio varía dependiendo del tipo de terapia (online o presencial).", 'En el apartado de «Terapias», encontrarás toda la información que necesites con respecto a las tarifas: <a href="terapia-online.html#precios">precios de la terapia online</a> y <a href="terapia-presencial.html#precios">precios de la terapia presencial</a>.']),
 ("¿Cuánto dura el proceso de terapia?", ["Me encantaría poder decirte una duración específica, pero esto dependerá de la gravedad, tipo de problema y del compromiso que adquieras con el propio proceso."]),
 ("¿Cada cuánto tiempo tendría que hacer sesiones?", ["Soy bastante flexible en esto porque entiendo que no todo el mundo puede costearse una sesión semanal. Aun así, te dejo mi punto de vista sobre cómo me gusta trabajar:",
   "Al menos en el primer mes, como nos vamos a estar conociendo, preferiría poder vernos de forma semanal para que el proceso sea mucho más fluido.",
   "Una vez hayamos propuesto objetivos y comencemos el tratamiento, podríamos empezar a trabajar de forma quincenal y, según se vayan notando mejorías, comenzaríamos a espaciar cada vez más las sesiones hasta que diésemos por finalizada la terapia.",
   "Sin embargo, sí que desaconsejo totalmente reservar de forma mensual porque el proceso se suele estancar bastante y los cambios no suelen ser tan continuados.",
   "De todas formas, como comentaba, soy bastante flexible y me gusta tener en cuenta la situación única y especial de cada persona."]),
 ("¿Y si no me gusta mi psicóloga?", ["Hay veces que esto puede ocurrir, es normal, no siempre se puede cuadrar con todo el mundo y no pasa nada. En este caso, te animo a comunicármelo para que podamos buscar juntxs diferentes opciones de tratamiento o diferentes profesionales.",
   "Quiero que entiendas que no estás solx en esto y que yo siempre intentaré ayudarte en la medida de lo posible porque tu bienestar es lo más importante.",
   "En el caso de haber pagado un bono y no haberlo podido terminar, te doy la opción de que puedas regalárselo a otra persona para que pueda beneficiarse y que no quede sin usarse."]),
]


def p_faq():
    c = cabecera("Preguntas frecuentes sobre la terapia", "Todo lo que necesitas saber.",
                 '<p class="lead">Respuestas a tus preguntas más comunes.</p>'
                 '<p>En esta sección he recogido las preguntas que más suelen surgir, para que encuentres las respuestas que necesitas de forma fácil y rápida. Sé que, a veces, surgen dudas o inquietudes y quiero que sepas que estoy aquí para ayudarte en todo momento.</p>'
                 '<p>Aquí te cuento un poco sobre cómo trabajo, mis servicios y todo lo que necesitas saber para sentirte más tranquilx. Si algo no está claro o tienes cualquier otra pregunta, no dudes en contactarme.</p>'
                 '<p class="destacado-frase">Estoy para acompañarte en cada paso del proceso.</p>',
                 "img/cristina-sombrero.jpg", "Cristina sonriendo tras un sombrero de paja", "50% 30%")
    items = "".join(f'<details class="rev"><summary>{q}</summary><div>{"".join(p if p.startswith("<ul>") else f"<p>{p}</p>" for p in ps)}</div></details>' for q, ps in FAQ)
    cuerpo = "\n".join([c, f'''  <section class="band blanco">
    <div class="wrap faq">{items}</div>
  </section>''', f'''  <section class="band azul">
    <div class="wrap centro-col rev">
      <h2>¿No encontraste lo que buscabas?</h2>
      <p>Contáctame por WhatsApp y te ayudo personalmente.</p>
      {botones(("Pregunta sin compromiso", WHATSAPP))}
    </div>
  </section>'''])
    return pagina("preguntas-frecuentes.html", "Preguntas frecuentes sobre la terapia psicológica | Psicalma el alma",
                  "Dudas sobre la terapia psicológica online y en Cáceres: cómo son las sesiones, cuánto duran y cuestan, cada cuánto hacerlas y qué pasa si necesitas cancelar.", cuerpo,
                  datos=[{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                      {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer",
                       "text": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", " ".join(ps))).strip()}} for q, ps in FAQ]}])


def p_contacto(form_html):
    c = cabecera("Pide cita con tu psicóloga en Cáceres u online", "Contacta sin compromiso.",
                 '<p class="lead">Cuéntame un poco sobre ti y te responderé por mail.</p>'
                 '<p>Si lo prefieres, también puedes reservar directamente tu cita o escribirme por WhatsApp.</p>',
                 "img/cristina-puente.jpg", "Cristina sonriendo junto a un puente de piedra en el campo", "36% 40%",
                 botones(("Reserva tu cita aquí", DOCTORALIA), ("WhatsApp · 685 012 492", WHATSAPP)))
    extra = '''<div class="rgpd" style="margin-top:14px">
            <p class="rgpd-tit">Información sobre este formulario</p>
            <p>Todos tus datos están completamente a salvo con nosotros ya que cumplimos con el nuevo Reglamento General de Protección de Datos y esta es la información que debes saber:</p>
            <dl>
              <dt>Responsable</dt><dd>Cristina Rosa Gil (Psicalma el alma).</dd>
              <dt>Finalidad</dt><dd>Responder al mensaje que me has enviado a través de este formulario.</dd>
              <dt>Legitimación</dt><dd>Tu consentimiento de que quieres comunicarte conmigo.</dd>
              <dt>Destinatarios</dt><dd>Tus datos estarán guardados de la forma más segura que existe en Webempresa, que es nuestro proveedor de email y hosting.</dd>
              <dt>Derechos</dt><dd>Por supuesto, tienes derecho a acceder, rectificar, limitar y suprimir todos tus datos.</dd>
            </dl>
          </div>'''
    cuerpo = "\n".join([c, datos_contacto("blanco"), f'''  <section class="band papel" id="formulario">
    <div class="wrap duo-form">
      <div class="rev">
        <p class="etiqueta">Escríbeme</p>
        <h2>Cuéntame qué te trae por aquí.</h2>
        <p style="margin-top:18px">Para cumplir con la Ley de Protección de Datos y que tus datos estén a salvo (me importa muchísimo este tema), debes leer y aceptar mi <a href="https://psicalmaelalma.com/politica-de-privacidad-3/">política de privacidad</a>.</p>
        <div class="arco" style="max-width:340px;margin-top:30px"><img src="img/manos-te.jpg" alt="Manos sujetando una taza de té junto a la ventana"></div>
      </div>
      <div>
        {form_html}
        {extra}
      </div>
    </div>
  </section>'''])
    return pagina("contacto.html", "Contacto y cita | Psicóloga en Cáceres y online · Psicalma el alma",
                  "Pide cita con Cristina Rosa Gil, psicóloga especialista en trauma y gestión emocional en Cáceres y online: formulario, WhatsApp 685 01 24 92 o info@psicalmaelalma.com.", cuerpo, datos=[NEGOCIO])


INDEX_TITULO = "Psicóloga en Cáceres y online, especialista en trauma | Psicalma el alma"
INDEX_DESC = ("Cristina Rosa Gil, psicóloga para adultos especializada en trauma y gestión emocional. "
              "Terapia integradora, EMDR e IFS online y próximamente presencial en Cáceres.")


def main():
    idx = (R / "index.html").read_text(encoding="utf-8")
    # 1) estilos y script comunes
    m = re.search(r"<style>\n(.*?)</style>", idx, re.S)
    if m:
        (R / "css").mkdir(exist_ok=True)
        (R / "css" / "estilo.css").write_text(m.group(1), encoding="utf-8")
        idx = idx.replace(m.group(0), '<link rel="stylesheet" href="css/estilo.css">')
    m = re.search(r"<script>\n(.*?)</script>", idx, re.S)
    if m:
        (R / "js").mkdir(exist_ok=True)
        (R / "js" / "web.js").write_text(m.group(1), encoding="utf-8")
        idx = idx.replace(m.group(0), '<script src="js/web.js"></script>')
    # 2) cabecera y pie comunes en la portada
    idx = re.sub(r"<header>.*?</header>", header("index.html"), idx, flags=re.S)
    idx = re.sub(r"<footer>.*?</footer>", FOOTER, idx, flags=re.S)
    idx = re.sub(r'<link rel="preconnect".*?display=swap" rel="stylesheet">', FUENTES, idx, flags=re.S)
    idx = idx.replace('href="https://psicalmaelalma.com/sobre-mi-psicalma-el-alma/"', 'href="sobre-mi.html"')
    idx = idx.replace('href="https://psicalmaelalma.com/terapia-online/"', 'href="terapia-online.html"')
    idx = idx.replace('href="https://psicalmaelalma.com/terapia-presencial/"', 'href="terapia-presencial.html"')
    idx = re.sub(r"<title>.*?</title>\n<meta name=\"description\"[^>]*>(\n<meta name=\"robots\".*?)?(?=\n<link rel=\"preconnect\")",
                 lambda m: seo_head("index.html", INDEX_TITULO, INDEX_DESC, [NEGOCIO]), idx, count=1, flags=re.S)
    (R / "index.html").write_text(idx, encoding="utf-8")
    paginas = ["", "sobre-mi.html", "terapias.html", "terapia-online.html", "terapia-presencial.html", "tipos-de-terapia.html",
               "cuentos-para-el-alma.html", "preguntas-frecuentes.html", "contacto.html"]
    (R / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{DOMINIO}{x}</loc></url>\n" for x in paginas) + "</urlset>\n", encoding="utf-8")
    (R / "robots.txt").write_text("User-agent: *\nAllow: /\n"
        + f"Sitemap: {DOMINIO}sitemap.xml\n", encoding="utf-8")
    # 3) formulario reutilizado en contacto
    f0 = idx.index('<form id="form"'); f1 = idx.index('</form>') + len('</form>')
    r0 = idx.index('<div class="rgpd">'); r1 = idx.index('</dl>', r0) + len('</dl>\n          </div>')
    form_html = idx[f0:f1] + "\n          " + idx[r0:r1]
    for nombre, fn in [("sobre-mi.html", p_sobre_mi), ("terapias.html", p_terapias), ("terapia-online.html", p_online),
                       ("terapia-presencial.html", p_presencial), ("tipos-de-terapia.html", p_tipos),
                       ("cuentos-para-el-alma.html", p_cuentos), ("preguntas-frecuentes.html", p_faq)]:
        (R / nombre).write_text(fn(), encoding="utf-8")
    (R / "contacto.html").write_text(p_contacto(form_html), encoding="utf-8")
    print("ok")


if __name__ == "__main__":
    main()
