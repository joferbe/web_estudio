"""Genera las páginas de la web a partir de contenido.py. Uso: python generar.py"""
import html, json
from pathlib import Path
from contenido import *

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
IMG = json.loads((AQUI / "imagenes.json").read_text(encoding="utf8"))
E = ESTUDIO
e = html.escape
paginas = []

LOGO = ('<svg class="logo" viewBox="30 108 836 717" aria-hidden="true" focusable="false">'
        '<path fill="currentColor" d="M455 108v427c0 190-75 289-214 289C131 824 60 760 30 646h53c32 89 92 133 158 133 '
        '109 0 166-79 166-244V108zM488 108h378v44H536v288h201v44H536v322h-48z"/>'
        '<path class="logo-raya" d="M567 778h299v28H567z"/></svg>')


def foto(nombre, alt, sizes="100vw", prioridad=False, clase="", foco=""):
    d = IMG[nombre]
    def conjunto(ext):
        return ", ".join(f"{{p}}img/{nombre}-{w}.{ext} {w}w" for w in d["anchos"])
    medio = min(d["anchos"], key=lambda w: abs(w - 1200))
    carga = 'fetchpriority="high"' if prioridad else 'loading="lazy"'
    estilo = f' style="object-position:{foco}"' if foco else ""
    return (f'<picture{f" class={clase!r}" if clase else ""}>'
            f'<source type="image/avif" srcset="{conjunto("avif")}" sizes="{sizes}">'
            f'<source type="image/webp" srcset="{conjunto("webp")}" sizes="{sizes}">'
            f'<img src="{{p}}img/{nombre}-{medio}.webp" width="{d["w"]}" height="{d["h"]}" alt="{e(alt)}" '
            f'{carga} decoding="async"{estilo}></picture>')


# Seguridad: solo se cargan cosas de la propia web, del contador (GoatCounter) y del formulario (Web3Forms y hCaptcha).
CSP = ("default-src 'self'; base-uri 'self'; object-src 'none'; form-action 'self' https://api.web3forms.com; "
       "script-src 'self' https://gc.zgo.at https://web3forms.com https://js.hcaptcha.com https://*.hcaptcha.com; "
       "style-src 'self' 'unsafe-inline' https://*.hcaptcha.com; img-src 'self' data: https://*.goatcounter.com https://*.hcaptcha.com; "
       "connect-src 'self' https://api.web3forms.com https://*.goatcounter.com https://*.hcaptcha.com; "
       "frame-src https://*.hcaptcha.com; font-src 'self'; upgrade-insecure-requests")
MEDIR = (f'<script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>\n'
         if GOATCOUNTER else "")
DATA_CLAVE = f' data-clave="{FORMULARIO}"' if FORMULARIO else ""
NOTA_FORM = ('<p class="nota">Al pulsar «Enviar», el mensaje nos llega por correo y te contestamos por el teléfono o el correo que nos dejes. '
             'Si lo prefieres, ábrelo en WhatsApp y envíalo tú.</p>' if FORMULARIO else
             '<p class="nota">Al pulsar se abre tu correo o tu WhatsApp con el mensaje escrito. Lo revisas y lo envías tú: esta página no guarda nada.</p>')
CAMPOS_CONTACTO = ('<div class="par">\n'
                   '<div class="campo"><label for="telefono">Teléfono</label><input id="telefono" name="telefono" type="tel" autocomplete="tel" aria-describedby="err-contacto"></div>\n'
                   '<div class="campo"><label for="correo">Correo</label><input id="correo" name="correo" type="email" autocomplete="email" aria-describedby="err-contacto"></div>\n'
                   '</div>\n<p class="error" id="err-contacto" hidden>Déjanos un teléfono o un correo para contestarte.</p>\n'
                   '<input type="checkbox" name="botcheck" tabindex="-1" autocomplete="off" aria-hidden="true" style="display:none">\n'
                   if FORMULARIO else "")
BOTON_ENVIAR = "Enviar" if FORMULARIO else "Abrir en el correo"
CAPTCHA = ('<div class="campo"><div class="h-captcha" data-captcha="true"></div>'
           '<p class="error" id="err-captcha" hidden>Marca la casilla de verificación para enviar.</p></div>\n'
           '<script src="https://web3forms.com/client/script.js" async defer></script>\n' if FORMULARIO else "")
TEXTO_FORM = (" El formulario se envía con Web3Forms, que nos reenvía tu mensaje al correo del estudio. Para evitar envíos masivos, "
              "antes de enviar hCaptcha comprueba que no eres un programa automático; para eso trata datos técnicos de tu navegador "
              "y puede usar una cookie propia, solo en la página de contacto." if FORMULARIO else "")
TEXTO_MEDIR = ("Esta web no usa cookies y no guarda lo que escribes en el formulario. Cuenta las visitas con GoatCounter, "
               "sin cookies y sin identificarte: solo qué páginas se ven, desde dónde se llega y cuántas consultas se hacen de cada trámite." if GOATCOUNTER else
               "Esta web no usa cookies, no mide las visitas y no guarda lo que escribes en el formulario.")


def whatsapp(texto=""):
    from urllib.parse import quote
    return f'https://wa.me/{E["tel_int"][1:]}' + (f"?text={quote(texto)}" if texto else "")


def pagina(ruta, titulo, descripcion, cuerpo, activa="", og="og-local-vivienda-comedor.jpg",
           clase="", migas=None, datos=None, indexar=True, cabeza="", contacto=None):
    p = "../" * ruta.count("/")
    if ruta == "404.html":
        p = "/"
    url = f"{DOMINIO}/" if ruta == "index.html" else f"{DOMINIO}/{ruta}"
    menu = "".join(
        f'<li><a href="{p}{r}"{" aria-current=" + chr(34) + ("page" if r == ruta else "true") + chr(34) if a == activa else ""}>{n}</a></li>'
        for a, r, n in (("proyectos", "proyectos.html", "Proyectos"), ("tramites", "tramites.html", "Trámites"),
                        ("estudio", "estudio.html", "Estudio"), ("contacto", "contacto.html", "Contacto")))
    bloques = list(datos or [])
    if migas:
        bloques.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": f"{DOMINIO}/{r}"} for i, (n, r) in enumerate(migas)]})
    ld = "".join(f'<script type="application/ld+json">{json.dumps(b, ensure_ascii=False)}</script>\n' for b in bloques)
    # Barra fija de contacto: solo se ve en el móvil. contacto = (enlace de WhatsApp, enlace al formulario)
    barra = (f'<div class="barra"><a href="{contacto[0]}">WhatsApp</a><a href="{p}{contacto[1]}">Escribir</a></div>\n' if contacto else "")
    if contacto:
        clase = f"{clase} con-barra".strip()
    area = f'<li><a href="{e(AREA_CLIENTE_URL)}">Área de cliente</a></li>' if AREA_CLIENTE_URL else ""
    doc = f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(descripcion)}">
{f'<link rel="canonical" href="{url}">' if indexar else '<meta name="robots" content="noindex">'}
<meta property="og:type" content="website">
<meta property="og:locale" content="es_ES">
<meta property="og:site_name" content="{E["nombre"]}">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(descripcion)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMINIO}/img/{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{p}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{p}apple-touch-icon.png">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<link rel="stylesheet" href="{p}estilo.css">
{cabeza}{MEDIR}{ld}</head>
<body{f' class="{clase}"' if clase else ""}>
<a class="salto" href="#contenido">Ir al contenido</a>
<header class="cabecera">
<a class="marca" href="{p}index.html" aria-label="{E["nombre"]}, inicio">{LOGO}<span>Joel Ferre Estudio</span></a>
<nav aria-label="Principal"><ul>{menu}</ul></nav>
</header>
<main id="contenido">
{cuerpo.replace("{p}", p)}
</main>
<footer class="pie">
<div class="pie-datos">
<p class="pie-nombre">{E["nombre"]}</p>
<address>{E["calle"]}<br>{E["cp"]} {E["municipio"]}, {E["provincia"]}</address>
<p><a href="tel:{E["tel_int"]}">{E["telefono"]}</a><br><a href="mailto:{E["correo"]}">{E["correo"]}</a></p>
</div>
<ul class="pie-legal"><li><a href="{p}aviso-legal.html">Aviso legal</a></li><li><a href="{p}privacidad.html">Privacidad</a></li>{area}</ul>
</footer>
{barra}</body>
</html>
'''
    destino = RAIZ / ruta
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(doc, encoding="utf8", newline="\n")
    if indexar:
        paginas.append(url)


NEGOCIO = {
    "@context": "https://schema.org", "@type": "ProfessionalService", "@id": f"{DOMINIO}/#estudio",
    "name": E["nombre"],
    "description": "Estudio de arquitectura en Banyeres de Mariola (Alicante): proyectos de vivienda, reformas, cubiertas y trámites técnicos.",
    "url": f"{DOMINIO}/", "logo": f"{DOMINIO}/apple-touch-icon.png", "image": f"{DOMINIO}/img/og-local-vivienda-comedor.jpg",
    "telephone": E["tel_int"], "email": E["correo"], "foundingDate": "2021",
    "founder": {"@type": "Person", "name": E["titular"], "jobTitle": "Arquitecto"},
    "address": {"@type": "PostalAddress", "streetAddress": E["calle"], "postalCode": E["cp"],
                "addressLocality": E["municipio"], "addressRegion": E["provincia"], "addressCountry": "ES"},
    "areaServed": ["Banyeres de Mariola", "Beneixama", "Bocairent", "Biar", "Camp de Mirra", "Cañada", "Castalla"],
}


def pie_foto(p, enlace=True):
    return (f'<figcaption><span class="nombre">{e(p["nombre"])}</span>'
            f'<span class="lugar">{e(p["lugar"])}. {e(p["imagenes_son"])}</span><span class="ver">Ver el proyecto</span></figcaption>')


def tarjeta(p, clase, sizes, n=0):
    img, alt, *_ = p["galeria"][n]
    return (f'<a class="obra {clase}" href="{{p}}proyectos/{p["slug"]}.html"><figure>'
            f'{foto(img, alt, sizes, foco=p["foco"])}{pie_foto(p)}</figure></a>')


def en_obra(ps):
    """Obras sin foto de portada: van en una lista, y sus imágenes se ven dentro de la ficha."""
    if not ps:
        return ""
    filas = "".join(f'<li><a href="{{p}}proyectos/{p["slug"]}.html"><span class="caso">{e(p["nombre"])}</span>'
                    f'<span class="tramite">{e(p["tipo"])}. Ver las fotos de la obra</span></a></li>' for p in ps)
    return f'<section><h2>Durante la obra</h2><ul class="casos">{filas}</ul></section>'


def lista_tramites():
    filas = "".join(f'<li><a href="{{p}}tramites/{t["slug"]}.html"><span class="caso">{e(t["situacion"])}</span>'
                    f'<span class="tramite">{e(t["corto"])}</span></a></li>' for t in TRAMITES)
    return f'<ul class="casos">{filas}</ul>'


def lista_obras():
    return ('<ul class="casos">' + "".join(f'<li><a href="{{p}}obras/{o["slug"]}.html"><span class="caso">{e(o["situacion"])}</span>'
            f'<span class="tramite">{e(o["nombre"])}</span></a></li>' for o in OBRAS) + "</ul>")


def lista(xs):
    return "<ul>" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"


def bloque_preguntas(pares):
    if not pares:
        return ""
    dudas = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in pares)
    return f'<section><h2>Preguntas frecuentes</h2><div class="prosa">{dudas}</div></section>'


def servicio(nombre, descripcion, ruta):
    return {"@context": "https://schema.org", "@type": "Service", "name": nombre, "serviceType": nombre,
            "description": descripcion, "url": f"{DOMINIO}/{ruta}",
            "provider": {"@id": f"{DOMINIO}/#estudio", "@type": "ProfessionalService", "name": E["nombre"],
                         "telephone": E["tel_int"], "address": NEGOCIO["address"]}}


# ---------- Inicio ----------
por = {p["slug"]: p for p in PROYECTOS}
portada = por["antiguo-local-a-vivienda"]
img, alt, *_ = next(x for x in portada["galeria"] if x[0] == "local-vivienda-terraza")
inicio = f'''
<section class="portada">
{foto(img, alt, "(max-width: 800px) and (orientation: portrait) 240vw, (max-aspect-ratio: 16/9) 178vh, 100vw", True)}
<h1>Arquitectura en<br>Banyeres de Mariola</h1>
<a class="portada-pie" href="{{p}}proyectos/{portada["slug"]}.html">{e(portada["nombre"])}. Render</a>
</section>
<section class="presentacion">
<p class="grande">Proyectamos casas, reformamos las que ya están y arreglamos los papeles de unas y otras.</p>
<p>Somos un estudio de pueblo, abierto en 2021. Llevamos cada encargo desde la primera visita hasta los papeles del final.</p>
</section>
<section class="obras" aria-labelledby="t-obras">
<h2 id="t-obras">Proyectos</h2>
<div class="reja">
{tarjeta(por["reforma-de-un-piso"], "grande-izq", "(max-width: 800px) 100vw, 66vw")}
{tarjeta(por["cubierta-pista-escolar"], "chica-der", "(max-width: 800px) 100vw, 30vw", 3)}
{tarjeta(por["cubierta-casas-de-campo"], "entera", "100vw")}
</div>
<p class="mas"><a class="enlace" href="{{p}}proyectos.html">Ver los {len(PROYECTOS)} proyectos</a></p>
</section>
<section class="tramites" aria-labelledby="t-tipos">
<div class="tramites-cab"><h2 id="t-tipos">Obras</h2>
<p>Qué se puede hacer, qué incluye nuestro trabajo y las dudas que más se repiten.</p></div>
{lista_obras()}
</section>
<section class="tramites" aria-labelledby="t-tramites">
<div class="tramites-cab"><h2 id="t-tramites">Trámites</h2>
<p>Busca tu caso. En cada uno explicamos cuándo hace falta, qué incluye y qué papeles tienes que reunir.</p></div>
{lista_tramites()}
</section>
<section class="cierre">
<h2>Cuéntanos qué tienes entre manos</h2>
<p>Una casa por hacer, una gotera o una carta del ayuntamiento. Con unas fotos y la dirección ya podemos orientarte.</p>
<p class="acciones"><a class="boton" href="{{p}}contacto.html">Escribir al estudio</a> <a class="enlace" href="tel:{E["tel_int"]}">{E["telefono"]}</a></p>
</section>
'''
pagina("index.html", "Joel Ferre Estudio | Arquitecto en Banyeres de Mariola (Alicante)",
       "Estudio de arquitectura en Banyeres de Mariola. Vivienda, reformas y cubiertas. Certificados energéticos, segunda ocupación, informes de edificios, legalizaciones y licencias.",
       inicio, clase="inicio", datos=[NEGOCIO], contacto=(whatsapp(), "contacto.html"))

# ---------- Proyectos ----------
ritmo = ["entera", "entera", "izq", "der", "entera"]   # una por cada proyecto con portada
orden = ["antiguo-local-a-vivienda", "reforma-de-un-piso", "cubierta-casas-de-campo", "vivienda-nueva-con-patio", "cubierta-pista-escolar",
         "reforma-con-terraza", "cubierta-de-rollizos"]
con_foto = [s for s in orden if por[s].get("portada", True)]
tam = {"entera": "100vw", "izq": "(max-width: 800px) 100vw, 58vw", "der": "(max-width: 800px) 100vw, 38vw",
       "der2": "(max-width: 800px) 100vw, 38vw", "izq2": "(max-width: 800px) 100vw, 58vw"}
cuerpo = f'''
<div class="titular"><h1>Proyectos</h1>
<p>Vivienda, reforma, cubiertas y algún encargo público. En cada imagen decimos si es un render o una foto.</p></div>
<div class="obras"><div class="reja">
{"".join(tarjeta(por[s], c, tam[c]) for s, c in zip(con_foto, ritmo, strict=True))}
</div></div>
<div class="hoja">{en_obra([por[s] for s in orden if s not in con_foto])}</div>'''
pagina("proyectos.html", "Proyectos de arquitectura | Joel Ferre Estudio",
       "Viviendas, reformas, cambios de uso y cubiertas proyectadas por Joel Ferre Estudio en Banyeres de Mariola.",
       cuerpo, "proyectos", og="og-local-vivienda-comedor.jpg",
       migas=[("Inicio", ""), ("Proyectos", "proyectos.html")])

for i, s in enumerate(orden):
    p = por[s]
    sig = por[orden[(i + 1) % len(orden)]]
    img, alt, *_ = p["galeria"][0]
    chica = IMG[img]["w"] < 1400
    figs = ""
    abre = p.get("portada", True)          # sin portada, la ficha empieza por el título y la galería lleva todas las fotos
    resto = [list(x) for x in p["galeria"][1 if abre else 0:]]
    racha = 0
    for k, x in enumerate(resto):          # una imagen sin pareja va sola y más grande
        racha = racha + 1 if x[3] == "media" else 0
        if racha % 2 and (k + 1 == len(resto) or resto[k + 1][3] != "media"):
            x[3] = "suelta"
    for n, a, pie, fmt in resto:
        vert = " vertical" if IMG[n]["h"] > IMG[n]["w"] else ""
        sz = "100vw" if fmt == "ancha" else "(max-width: 800px) 100vw, 48vw"
        figs += f'<figure class="{fmt}{vert}">{foto(n, a, sz)}{f"<figcaption>{e(pie)}</figcaption>" if pie else ""}</figure>'
    cuerpo = f'''
<article class="proyecto">
{f'<div class="proyecto-foto{" contenida" if chica else ""}">{foto(img, alt, "100vw", True, foco=p["foco"])}</div>' if abre else ""}
<div class="proyecto-texto">
<div><h1>{e(p["nombre"])}</h1>
<dl class="ficha"><div><dt>Lugar</dt><dd>{e(p["lugar"])}</dd></div><div><dt>Tipo</dt><dd>{e(p["tipo"])}</dd></div>
<div><dt>Trabajo</dt><dd>{e(p["trabajo"])}</dd></div><div><dt>Estado</dt><dd>{e(p["estado"])}</dd></div>
<div><dt>Imágenes</dt><dd>{e(p["imagenes_son"])}</dd></div></dl></div>
<div class="prosa"><p class="grande">{e(p["resumen"])}</p>{"".join(f"<p>{e(t)}</p>" for t in p["texto"])}</div>
</div>
<div class="galeria">{figs}</div>
</article>
<nav class="siguiente" aria-label="Otros proyectos"><a href="{{p}}proyectos/{sig["slug"]}.html"><span>Siguiente proyecto</span><strong>{e(sig["nombre"])}</strong></a>
<a class="enlace" href="{{p}}proyectos.html">Todos los proyectos</a></nav>'''
    nombres = {t["slug"]: t["nombre"] for t in TRAMITES}
    tipo = next((o for o in OBRAS if o["slug"] == p.get("obra")), None)
    suya = f'<li><a href="{{p}}obras/{tipo["slug"]}.html">{e(tipo["nombre"])}</a></li>' if tipo else ""
    enlaces = "".join(f'<li><a href="{{p}}tramites/{x}.html">{e(nombres[x])}</a></li>' for x in p["tramites"])
    cuerpo += f'''
<nav class="otros" aria-labelledby="rel-t"><h2 id="rel-t">{"Una obra como esta" if tipo else "Trámites para una obra como esta"}</h2><ul>{suya}{enlaces}</ul></nav>'''
    og = f'og-{p.get("og", img)}.jpg'
    assert (RAIZ / "img" / og).exists(), og
    pagina(f"proyectos/{s}.html", f'{p["nombre"]}, {p["lugar"]} | Joel Ferre Estudio',
           f'{p["tipo"]} en {p["lugar"]}. {p["resumen"]}', cuerpo, "proyectos", og=og, contacto=(whatsapp(), "contacto.html"),
           migas=[("Inicio", ""), ("Proyectos", "proyectos.html"), (p["nombre"], f"proyectos/{s}.html")])

# ---------- Trámites ----------
cuerpo = f'''
<div class="titular"><h1>Trámites</h1>
<p>Busca tu caso en la lista. Si no lo encuentras o no sabes qué te están pidiendo, mándanos una foto de la carta o del correo.</p></div>
<section class="tramites sola" aria-label="Lista de trámites">{lista_tramites()}</section>
<section class="cierre"><h2>No está mi caso</h2>
<p>También hacemos planos del estado actual, informes periciales y de patologías, y consultas de normativa urbanística.</p>
<p class="acciones"><a class="boton" href="{{p}}contacto.html">Preguntar</a></p></section>'''
pagina("tramites.html", "Trámites de vivienda, obras y locales | Joel Ferre Estudio",
       "Certificado energético, segunda ocupación, informe de evaluación del edificio, legalizaciones, licencias, división horizontal, Catastro, actividades y subvenciones.",
       cuerpo, "tramites", migas=[("Inicio", ""), ("Trámites", "tramites.html")])

for i, t in enumerate(TRAMITES):
    otros = "".join(f'<li><a href="{{p}}tramites/{o["slug"]}.html">{e(o["nombre"])}</a></li>' for o in TRAMITES if o is not t)
    imagen = ""
    if t.get("imagen"):
        n, a, pie = t["imagen"]
        imagen = f'<figure class="tramite-foto">{foto(n, a, "(max-width: 800px) 100vw, 62vw")}<figcaption>{e(pie)}</figcaption></figure>'
    wa = whatsapp(f'Hola. Quería preguntar por: {t["nombre"].lower()}. ')
    formulario = f'contacto.html?tramite={t["slug"]}'
    preguntas = bloque_preguntas(t.get("preguntas"))
    cuerpo = f'''
<article class="hoja">
<header><p class="situacion">{e(t["situacion"])}</p><h1>{e(t["nombre"])}</h1><p class="grande">{e(t["entrada"])}</p>
<p class="acciones"><a class="boton" href="{{p}}{formulario}">Pedir presupuesto</a> <a class="enlace" href="{wa}">WhatsApp</a></p></header>
<section><h2>Cuándo hace falta</h2>{lista(t["cuando"])}</section>
<section><h2>Qué incluye</h2>{lista(t["incluye"])}</section>
{imagen}
<section><h2>Qué necesitamos de ti</h2>{lista(t["necesitamos"])}</section>
{preguntas}
<section><h2>Cómo se pide</h2><div><p>{e(t["pide"])}</p>
<p class="acciones"><a class="boton" href="{{p}}contacto.html?tramite={t["slug"]}">Pedirlo por correo</a> <a class="enlace" href="{wa}">WhatsApp</a> <a class="enlace" href="tel:{E["tel_int"]}">{E["telefono"]}</a></p></div></section>
</article>
<nav class="otros" aria-labelledby="otros-t"><h2 id="otros-t">Otros trámites</h2><ul>{otros}</ul></nav>'''
    pagina(f'tramites/{t["slug"]}.html', f'{t["titulo"]} | Joel Ferre Estudio', t["descripcion"], cuerpo,
           "tramites", contacto=(wa, formulario), datos=[servicio(t["nombre"], t["descripcion"], f'tramites/{t["slug"]}.html')], og="og-forjado-de-rollizos.jpg" if t.get("imagen") else "og-local-vivienda-comedor.jpg",
           migas=[("Inicio", ""), ("Trámites", "tramites.html"), (t["nombre"], f'tramites/{t["slug"]}.html')])

# ---------- Obras ----------
for o in OBRAS:
    ruta = f'obras/{o["slug"]}.html'
    wa = whatsapp(f'Hola. Quería preguntar por: {o["nombre"].lower()}. ')
    formulario = f'contacto.html?tramite={o["slug"]}'
    fotos = [s for s in o["ejemplos"] if por[s].get("portada", True)]
    clases = ["izq", "der"] if len(fotos) == 2 else ["entera"]
    ejemplos = "".join(tarjeta(por[s], k, tam[k]) for s, k in zip(fotos, clases, strict=True))
    nombres = {t["slug"]: t["nombre"] for t in TRAMITES}
    enlaces = "".join(f'<li><a href="{{p}}tramites/{x}.html">{e(nombres[x])}</a></li>' for x in o["tramites"])
    enlaces += "".join(f'<li><a href="{{p}}obras/{x["slug"]}.html">{e(x["nombre"])}</a></li>' for x in OBRAS if x is not o)
    cuerpo = f'''
<article class="hoja">
<header><p class="situacion">{e(o["situacion"])}</p><h1>{e(o["nombre"])}</h1><p class="grande">{e(o["entrada"])}</p>
<p class="acciones"><a class="boton" href="{{p}}{formulario}">Pedir presupuesto</a> <a class="enlace" href="{wa}">WhatsApp</a></p></header>
<section><h2>Cuándo encaja</h2>{lista(o["casos"])}</section>
<section><h2>Qué incluye</h2>{lista(o["incluye"])}</section>
</article>
<section class="obras" aria-labelledby="t-ejemplos"><h2 id="t-ejemplos">{"Proyectos del estudio" if len(fotos) > 1 else "Un proyecto del estudio"}</h2>
<div class="reja">{ejemplos}</div></section>
<div class="hoja">
{en_obra([por[s] for s in o["ejemplos"] if s not in fotos])}
<section><h2>Qué necesitamos de ti</h2>{lista(o["necesitamos"])}</section>
{bloque_preguntas(o["preguntas"])}
<section><h2>Cómo empezar</h2><div><p>{e(o["pide"])}</p>
<p class="acciones"><a class="boton" href="{{p}}{formulario}">Escribir al estudio</a> <a class="enlace" href="{wa}">WhatsApp</a> <a class="enlace" href="tel:{E["tel_int"]}">{E["telefono"]}</a></p></div></section>
</div>
<nav class="otros" aria-labelledby="otros-t"><h2 id="otros-t">También te puede servir</h2><ul>{enlaces}</ul></nav>'''
    og = f'og-{por[fotos[0]]["galeria"][0][0]}.jpg'
    assert (RAIZ / "img" / og).exists(), og
    pagina(ruta, f'{o["titulo"]} | Joel Ferre Estudio', o["descripcion"], cuerpo, contacto=(wa, formulario), og=og,
           datos=[servicio(o["nombre"], o["descripcion"], ruta)], migas=[("Inicio", ""), (o["nombre"], ruta)])

# ---------- Estudio ----------
cuerpo = f'''
<div class="titular"><h1>Estudio</h1></div>
<figure class="franja pueblo">{foto("reforma-con-terraza-pueblo", "Casco antiguo de Banyeres de Mariola visto desde una terraza", "(max-width: 800px) 240vw, 100vw", True, foco="0% 50%")}</figure>
<section class="dos">
<h2>Quiénes somos</h2>
<div class="prosa"><p class="grande">Joel Ferre Estudio abrió en 2021 en Banyeres de Mariola, en la sierra, entre Alcoy y Villena.</p>
<p>Lo dirige {E["titular"]}, arquitecto colegiado en Alicante con el número {E["colegiado"]}.</p>
<p>Trabajamos sobre todo aquí y en los pueblos de al lado: Beneixama, Bocairent, Biar, Camp de Mirra, Cañada o Castalla. Son casas entre medianeras, con desnivel, con muros de piedra y forjados de rollizos, y cada ayuntamiento tiene sus normas.</p></div>
</section>
<section class="dos">
<h2>Cómo trabajamos</h2>
<div class="prosa"><h3>Primero, ver el sitio</h3><p>Medimos, hacemos fotos y preguntamos. Muchos problemas de obra vienen de un plano de partida mal tomado.</p>
<h3>Después, comprobar si se puede</h3><p>Antes de dibujar miramos qué permite la norma. Si algo no cabe, lo decimos al principio.</p>
<h3>El proyecto, en tres dimensiones</h3><p>Dibujamos la casa completa en un modelo del que salen los planos, las mediciones y las imágenes. Así se puede recorrer antes de empezar y los números cuadran con los planos.</p>
<h3>Y la obra, en la obra</h3><p>Vamos a verla, hablamos con los oficios y resolvemos allí lo que aparece al picar.</p></div>
</section>
<figure class="franja alta">{foto("cubierta-casas-de-campo-luz", "Sombra de los rollizos de una cubierta a medio desmontar sobre muros encalados", "100vw", foco="50% 25%")}<figcaption>Una cubierta de rollizos, a medio desmontar</figcaption></figure>
<section class="dos">
<h2>Qué hacemos</h2>
<div class="prosa"><p><a href="{{p}}obras/obra-nueva.html">Obra nueva</a> y <a href="{{p}}obras/reforma.html">reforma de viviendas</a>. <a href="{{p}}obras/cambio-de-uso.html">Cambios de uso de local a vivienda</a>. Cubiertas y refuerzos de estructura. Edificios y espacios públicos pequeños. Cálculo de estructura e instalaciones. Presupuestos y dirección de obra.</p>
<p>Y todos los <a href="{{p}}tramites.html">trámites</a> que rodean a un edificio, también si no hay obra de por medio.</p></div>
</section>
<section class="cierre"><h2>Pásate o escríbenos</h2><p>{E["calle"]}, {E["municipio"]}. Mejor si avisas antes: a menudo estamos en obra.</p>
<p class="acciones"><a class="boton" href="{{p}}contacto.html">Contacto</a></p></section>'''
pagina("estudio.html", "El estudio | Joel Ferre, arquitecto en Banyeres de Mariola",
       "Joel Ferre Estudio, abierto en 2021 en Banyeres de Mariola. Quiénes somos, cómo trabajamos y en qué municipios.",
       cuerpo, "estudio", migas=[("Inicio", ""), ("Estudio", "estudio.html")], datos=[NEGOCIO])

# ---------- Contacto ----------
op = "".join(f'<option value="{t["slug"]}">{e(t["nombre"])}</option>' for t in TRAMITES)
mapa = "https://www.openstreetmap.org/search?query=" + __import__("urllib.parse").parse.quote(f'Carrer de la Verge de la Misericòrdia, Banyeres de Mariola')
cuerpo = f'''
<div class="titular"><h1>Contacto</h1></div>
<div class="contacto">
<div class="datos">
<p class="dato-grande"><a href="tel:{E["tel_int"]}">{E["telefono"]}</a></p>
<p><a href="mailto:{E["correo"]}">{E["correo"]}</a></p>
<p><a href="https://wa.me/{E["tel_int"][1:]}">WhatsApp</a></p>
<address>{E["calle"]}<br>{E["cp"]} {E["municipio"]}<br>{E["provincia"]}</address>
</div>
<form id="formulario" novalidate data-correo="{E["correo"]}" data-whatsapp="{E["tel_int"][1:]}"{DATA_CLAVE}>
<h2>Escríbenos</h2>
{NOTA_FORM}
<div class="campo"><label for="nombre">Nombre</label><input id="nombre" name="nombre" autocomplete="name" required aria-describedby="err-nombre"><p class="error" id="err-nombre" hidden>Escribe tu nombre.</p></div>
<div class="par">
<div class="campo"><label for="asunto">Sobre qué</label><select id="asunto" name="asunto"><option value="">Elige una opción</option><option value="obra-nueva">Obra nueva</option><option value="reforma">Reforma</option><option value="cambio-de-uso">Cambio de uso de local a vivienda</option><optgroup label="Trámites">{op}</optgroup><option value="otro">Otra cosa</option></select></div>
<div class="campo"><label for="municipio">Municipio</label><input id="municipio" name="municipio"></div>
</div>
{CAMPOS_CONTACTO}<div class="campo"><label for="mensaje">Mensaje</label><textarea id="mensaje" name="mensaje" rows="6" required aria-describedby="err-mensaje"></textarea><p class="error" id="err-mensaje" hidden>Cuéntanos en un par de líneas qué necesitas.</p></div>
{CAPTCHA}<p class="acciones"><button class="boton" type="submit" value="correo">{BOTON_ENVIAR}</button> <button class="boton claro" type="submit" value="whatsapp">Abrir en WhatsApp</button></p>
<p id="aviso" role="status"></p>
<p class="nota">Puedes leer cómo tratamos los datos que nos envíes en <a href="{{p}}privacidad.html">Privacidad</a>.</p>
<noscript><p>El formulario necesita JavaScript. Puedes escribir directamente a <a href="mailto:{E["correo"]}">{E["correo"]}</a>.</p></noscript>
</form>
</div>'''
pagina("contacto.html", "Contacto | Joel Ferre Estudio, Banyeres de Mariola",
       f'Teléfono {E["telefono"]}, correo {E["correo"]}. {E["calle"]}, {E["municipio"]} ({E["provincia"]}).',
       cuerpo, "contacto", migas=[("Inicio", ""), ("Contacto", "contacto.html")], datos=[NEGOCIO],
       cabeza='<script src="contacto.js" defer></script>\n')

# ---------- Legales ----------
cuerpo = f'''
<article class="legal"><h1>Aviso legal</h1>
<h2>Titular de esta web</h2>
<p>En cumplimiento del artículo 10 de la Ley 34/2002, de servicios de la sociedad de la información y de comercio electrónico, estos son los datos del titular:</p>
<ul><li>Titular: {E["titular"]}, arquitecto. Nombre comercial: {E["nombre"]}.</li><li>NIF: {E["nif"]}</li>
<li>Domicilio: {E["calle"]}, {E["cp"]} {E["municipio"]} ({E["provincia"]})</li>
<li>Correo: <a href="mailto:{E["correo"]}">{E["correo"]}</a>. Teléfono: <a href="tel:{E["tel_int"]}">{E["telefono"]}</a></li>
<li>Colegiado n.º {E["colegiado"]} del {E["colegio"]}.</li>
<li>La profesión se rige por la Ley 38/1999, de ordenación de la edificación, y por las normas deontológicas de los colegios de arquitectos, disponibles en <a href="https://www.cscae.com">cscae.com</a>.</li></ul>
<h2>Para qué sirve</h2>
<p>La web da a conocer el estudio, sus proyectos y los trámites que hace. La información es general. No sustituye a una consulta sobre un caso concreto, y las normas cambian: antes de tomar una decisión, pregúntanos.</p>
<h2>Imágenes y textos</h2>
<p>Los proyectos, textos, planos e imágenes son del estudio. No se pueden reproducir con fines comerciales sin autorización por escrito. En cada proyecto se indica si las imágenes son renders o fotografías. Un render puede no coincidir en todo con la obra acabada.</p>
<p>La tipografía Questrial se distribuye con licencia <a href="{{p}}fuentes/OFL-Questrial.txt">SIL Open Font License 1.1</a>.</p>
<h2>Enlaces a otras webs</h2>
<p>Hay enlaces a servicios ajenos, como WhatsApp. El estudio no responde de su contenido ni de su funcionamiento.</p>
<h2>Ley aplicable</h2>
<p>Se aplica la ley española. Si eres consumidor, puedes acudir a los juzgados de tu domicilio.</p></article>'''
pagina("aviso-legal.html", "Aviso legal | Joel Ferre Estudio", "Datos del titular de la web de Joel Ferre Estudio y condiciones de uso.", cuerpo)

cuerpo = f'''
<article class="legal"><h1>Privacidad</h1>
<p class="grande">{TEXTO_MEDIR}{TEXTO_FORM}</p>
<h2>Quién trata tus datos</h2>
<p>{E["titular"]} ({E["nombre"]}), NIF {E["nif"]}, {E["calle"]}, {E["cp"]} {E["municipio"]}. Correo: <a href="mailto:{E["correo"]}">{E["correo"]}</a>.</p>
<h2>Qué datos y para qué</h2>
<p>Los que nos mandes por el formulario, por correo, por teléfono o por WhatsApp: nombre, forma de contacto y lo que cuentes de tu caso. Los usamos para contestarte, preparar un presupuesto y, si nos encargas el trabajo, hacerlo. No los usamos para publicidad.</p>
<h2>Con qué base legal</h2>
<p>Tu petición de información o de presupuesto y, después, el contrato. En las facturas y los expedientes, además, las obligaciones que marca la ley.</p>
<h2>Cuánto tiempo</h2>
<p>Las consultas que no llegan a encargo se borran cuando dejan de ser necesarias. Los datos de un encargo se conservan durante los plazos de responsabilidad profesional y fiscal.</p>
<h2>A quién se comunican</h2>
<p>Solo a quien haga falta para el trabajo: ayuntamientos, Generalitat, Catastro, colegio de arquitectos o colaboradores técnicos. El correo se gestiona con IONOS y con Gmail, de Google, y los mensajes de WhatsApp pasan por Meta. Esas empresas pueden tratar datos fuera de la Unión Europea con las garantías que exige el Reglamento europeo.</p>
<p>La web está alojada en GitHub Pages. GitHub puede registrar la dirección IP de las visitas por seguridad, como cualquier servidor.</p>
<h2>Tus derechos</h2>
<p>Puedes pedir acceso a tus datos, corregirlos, borrarlos, oponerte a su uso, limitarlo o pedir una copia para llevártela. Basta con un correo a <a href="mailto:{E["correo"]}">{E["correo"]}</a>. Si crees que no lo hemos atendido bien, puedes reclamar ante la Agencia Española de Protección de Datos, en <a href="https://www.aepd.es">aepd.es</a>.</p></article>'''
pagina("privacidad.html", "Privacidad | Joel Ferre Estudio", "Cómo trata Joel Ferre Estudio los datos que recibe. Web sin cookies" + ("." if GOATCOUNTER else " ni medición de visitas."), cuerpo)

cuerpo = '''
<div class="titular perdida"><h1>Esta página no existe</h1>
<p>Puede que la dirección sea de la web antigua. Prueba por aquí:</p>
<p class="acciones"><a class="enlace" href="{p}proyectos.html">Proyectos</a> <a class="enlace" href="{p}tramites.html">Trámites</a> <a class="enlace" href="{p}contacto.html">Contacto</a></p></div>'''
pagina("404.html", "Página no encontrada | Joel Ferre Estudio", "Página no encontrada.", cuerpo, indexar=False)

# ---------- Sitemap y robots ----------
(RAIZ / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"<url><loc>{u}</loc><lastmod>{ACTUALIZADO}</lastmod></url>\n" for u in paginas) + "</urlset>\n", encoding="utf8", newline="\n")
(RAIZ / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMINIO}/sitemap.xml\n", encoding="utf8", newline="\n")
print(len(paginas) + 1, "páginas")
