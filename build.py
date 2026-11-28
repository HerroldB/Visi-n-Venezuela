#!/usr/bin/env python3
"""Generador de sitio estático. Solo biblioteca estándar de Python 3.10+."""
from __future__ import annotations
import json
import html
from pathlib import Path
from datetime import date
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / 'content' / 'site.json').read_text(encoding='utf-8'))
SECTIONS = DATA['sections']
ALL = [(s, p) for s in SECTIONS for p in s['items']]
E = lambda s: html.escape(str(s), quote=True)

# Publicación sin rutas absolutas; compatible con usuario.github.io/nombre-repositorio/
def root_prefix(depth: int) -> str:
    return '../' * depth if depth else './'


def nav_markup(depth: int, active: str = '') -> str:
    pre = root_prefix(depth)
    sections = []
    for section in SECTIONS:
        dropdown = ''.join(f'<li><a href="{pre}{E(section["slug"])}/{E(p["slug"])}/">{E(p["title"])}</a></li>' for p in section['items'])
        is_current = active == section['slug']
        sections.append(f'''<div class="nav-group {'is-current' if is_current else ''}">
          <button class="nav-trigger" type="button" aria-expanded="false" aria-haspopup="true">{E(section['label'])}<svg viewBox="0 0 12 12" aria-hidden="true"><path d="m2.5 4.5 3.5 3.5 3.5-3.5"/></svg></button>
          <ul class="dropdown" aria-label="{E(section['label'])}">{dropdown}</ul>
        </div>''')
    return f'''<header class="site-header" id="top">
      <div class="topline"></div>
      <div class="header-inner container">
        <a class="brand" href="{pre}" aria-label="Visión Venezuela, volver al inicio">
          <span class="brand-symbol" aria-hidden="true"><span>V</span></span>
          <span class="brand-copy"><strong>VISIÓN <span>VENEZUELA</span></strong><small>{E(DATA['site_kicker'])}</small></span>
        </a>
        <button class="menu-toggle" type="button" aria-label="Abrir menú de navegación" aria-controls="nav-menu" aria-expanded="false"><span></span><span></span><span></span></button>
        <nav class="main-nav" id="nav-menu" aria-label="Navegación principal">
          <a class="nav-link {'is-current' if active == 'inicio' else ''}" href="{pre}">Inicio</a>
          {''.join(sections)}
          <a class="nav-link {'is-current' if active == 'faq' else ''}" href="{pre}faq/">FAQ</a>
        </nav>
      </div>
    </header>'''


def footer(depth: int) -> str:
    pre = root_prefix(depth)
    return f'''<footer class="footer">
      <div class="container footer-top">
        <div class="footer-brand"><span class="footer-kicker">{E(DATA['site_kicker'])}</span><strong>VISIÓN<br>VENEZUELA<span class="gold-dot">.</span></strong><p>Investigación independiente para simplificar normas y fortalecer instituciones.</p></div>
        <div class="footer-col"><h3>Explorar</h3><a href="{pre}gobierno/ideologia/">Principios</a><a href="{pre}leyes/constitucional/">Leyes</a><a href="{pre}proyectos/infraestructura/">Proyectos</a></div>
        <div class="footer-col"><h3>Documentos</h3><a href="{pre}objetivos/corto-plazo/">Hoja de ruta</a><a href="{pre}faq/">Preguntas frecuentes</a><a href="{pre}">Página principal</a></div>
        <div class="footer-col"><h3>Información</h3><p>Publicación independiente y en desarrollo.</p><p>Los materiales propuestos no son instrumentos jurídicos oficiales.</p></div>
      </div>
      <div class="container footer-bottom"><span>© {date.today().year} VISIÓN VENEZUELA · PROYECTO INDEPENDIENTE</span><a href="#top">VOLVER ARRIBA <span aria-hidden="true">↑</span></a></div>
    </footer>'''


def html_shell(title: str, desc: str, body: str, depth: int, active: str, extras: str='') -> str:
    pre = root_prefix(depth)
    return f'''<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light">
  <meta name="theme-color" content="#0c2948">
  <meta name="description" content="{E(desc)}">
  <meta property="og:title" content="{E(title)}">
  <meta property="og:description" content="{E(desc)}">
  <meta property="og:type" content="website">
  <title>{E(title)} | Visión Venezuela</title>
  <link rel="icon" href="{pre}assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{pre}assets/styles.css">
  <link rel="stylesheet" href="{pre}assets/reform.css">
  <script src="{pre}assets/app.js" defer></script>
  {extras}
</head>
<body>
  <a href="#contenido" class="skip-link">Saltar al contenido</a>
  {nav_markup(depth, active)}
  <main id="contenido">{body}</main>
  {footer(depth)}
</body>
</html>
'''


def main_page():
    body = (ROOT / 'content' / 'home.html').read_text(encoding='utf-8')
    (ROOT / 'index.html').write_text(html_shell('Inicio', DATA['site_description'], body, 0, 'inicio'), encoding='utf-8')


def item_page(section, item):
    key = f"{section['slug']}/{item['slug']}"
    override = DATA.get('overrides', {}).get(key, {})
    title = override.get('title', item['title'])
    intro = override.get('intro', item['intro'])
    summary = override.get('summary', f'Este apartado reunirá el diagnóstico, las propuestas y los documentos de trabajo relacionados con {title.lower()}. El contenido se publicará de manera progresiva y estará acompañado, cuando corresponda, por fuentes y referencias.')
    highlights = override.get('focus', ['Marco normativo e historia', 'Alternativas y consecuencias', 'Viabilidad y transición'])
    pdf = override.get('pdf', '').strip()
    images = override.get('images', [])
    status = override.get('status', 'En preparación')
    updated = override.get('updated', 'Pendiente de publicación')
    pre = '../../'
    if pdf:
        # Nunca se inyecta markup del JSON; las rutas son relativas al sitio.
        clean_pdf = E(pre + pdf.lstrip('/'))
        pdfbox = f'''<div class="pdf-frame"><iframe title="Documento PDF: {E(title)}" src="{clean_pdf}#toolbar=1" loading="lazy"></iframe></div><div class="document-actions"><a class="button button-primary" href="{clean_pdf}" target="_blank" rel="noopener">Abrir documento completo <span aria-hidden="true">↗</span></a><a class="text-link" href="{clean_pdf}" download>Descargar PDF <span aria-hidden="true">↓</span></a></div>'''
    else:
        pdfbox = '''<div class="pdf-empty"><div class="pdf-icon" aria-hidden="true"><svg viewBox="0 0 64 76"><path d="M10 2h31l13 14v58H10z"/><path d="M41 2v16h13"/><path d="M20 34h24M20 44h24M20 54h17"/></svg></div><div><span class="small-cap">DOCUMENTACIÓN</span><h3>Documento en preparación</h3><p>El PDF completo de esta propuesta se incorporará aquí cuando esté disponible.</p></div></div>'''
    tiles = ''.join(f'<div class="focus-row"><span>0{i+1}</span><span>{E(text)}</span><span aria-hidden="true">↗</span></div>' for i, text in enumerate(highlights[:4]))
    if not images:
        images = [{"placeholder": True, "caption": "Espacio reservado para fotografía o referencia visual"}, {"placeholder": True, "caption": "Espacio reservado para plano, imagen o documento visual"}]
    gallery = ''
    for i, im in enumerate(images[:6]):
        if im.get('src'):
            src = E(pre + im['src'].lstrip('/'))
            photo = f'<a href="{src}" target="_blank" rel="noopener" aria-label="Ampliar fotografía {i+1}"><img loading="lazy" alt="{E(im.get("alt", "Imagen de referencia"))}" src="{src}"></a>'
        else:
            photo = f'<div class="image-placeholder"><div class="placeholder-shape" aria-hidden="true"><i></i><i></i><i></i></div><span>IMAGEN / {i+1:02}</span></div>'
        gallery += f'<figure class="gallery-item">{photo}<figcaption>{E(im.get("caption", "Referencia visual"))}</figcaption></figure>'
    body = f'''
      <section class="subhero"><div class="container"><div class="crumbs"><a href="{pre}">Inicio</a><span>/</span><span>{E(section['label'])}</span><span>/</span><strong>{E(title)}</strong></div>
       <div class="subhero-row"><div><div class="eyebrow"><span class="eyebrow-line"></span> {E(section['label'].upper())} / DOCUMENTACIÓN</div><h1>{E(title)}<span class="gold-dot">.</span></h1><p>{E(intro)}</p></div><div class="subhero-index"><span>ÁREA</span><strong>{E(str(SECTIONS.index(section)+1).zfill(2))}</strong><i></i><small>{E(section['label'].upper())}</small></div></div>
      </div></section>
      <section class="body-section"><div class="container content-layout">
       <article class="article-content"><div class="status-line"><span class="status-pill"><span></span> {E(status)}</span><span>ÚLTIMA ACTUALIZACIÓN: {E(updated)}</span></div>
       <div class="vv-audit-panel" aria-label="Ficha de seguimiento de reforma"><div><span>BASE NORMATIVA</span><strong>{E(override.get('base_normativa', 'Por documentar'))}</strong></div><div><span>DICTAMEN DE VIABILIDAD</span><strong>{E(override.get('viabilidad', 'INDETERMINADA'))}</strong></div><div><span>INTERVENCIÓN PROPUESTA</span><strong>{E(override.get('intervencion', 'Por definir'))}</strong></div></div><section class="article-section" id="resumen"><div class="eyebrow muted"><span class="eyebrow-line"></span> 01 / DIAGNÓSTICO</div><h2>Alcance de la revisión</h2><p class="lead-paragraph">{E(summary)}</p><p class="subtle-para">Antes de cualquier recomendación se revisarán las fuentes oficiales, la base constitucional, la jerarquía y las dependencias normativas, además de los costos, riesgos y la viabilidad de implementación.</p>
       <div class="focus-list"><span class="small-cap">ELEMENTOS A EXAMINAR</span>{tiles}</div></section>
       <section class="article-section" id="documento"><div class="eyebrow muted"><span class="eyebrow-line"></span> 02 / DOCUMENTACIÓN TÉCNICA</div><h2>Informe y propuesta</h2><p>Consulta aquí el texto completo, su fundamentación y las referencias correspondientes.</p>{pdfbox}</section>
       <section class="article-section" id="referencias"><div class="eyebrow muted"><span class="eyebrow-line"></span> 03 / MATERIAL COMPLEMENTARIO</div><h2>Fuentes y apoyos visuales</h2><p>Las fuentes jurídicas y bibliográficas se consignarán en el informe; este apartado incorpora recursos visuales cuando sean pertinentes.</p><div class="gallery-grid">{gallery}</div></section></article>
       <aside class="article-sidebar"><div class="sticky-side"><div class="sidebar-label">EN ESTA PÁGINA</div><a href="#resumen"><span>01</span> Alcance y diagnóstico</a><a href="#documento"><span>02</span> Documento PDF</a><a href="#referencias"><span>03</span> Fuentes y apoyos</a><div class="side-divider"></div><span class="sidebar-label">ESTADO</span><p>Contenido en elaboración. La publicación final incorporará sus fuentes y documentos de respaldo.</p><a class="side-link" href="{pre}faq/">Preguntas frecuentes <span aria-hidden="true">↗</span></a></div></aside>
      </div></section>
      <section class="related-section"><div class="container related-inner"><div><div class="eyebrow muted"><span class="eyebrow-line"></span> CONTINUAR EXPLORANDO</div><h2>Más áreas de {E(section['label'].lower())}.</h2></div><div class="related-list">{related_links(section, item, pre)}</div></div></section>
    '''
    folder = ROOT / section['slug'] / item['slug']
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'index.html').write_text(html_shell(title, intro, body, 2, section['slug']), encoding='utf-8')


def related_links(section, item, pre):
    alternatives = [p for p in section['items'] if p['slug'] != item['slug']][:3]
    if not alternatives:
        alternatives = [s['items'][0] for s in SECTIONS if s['slug'] != section['slug']][:3]
    links = []
    for p in alternatives:
        group = section if p in section['items'] else next(s for s in SECTIONS if p in s['items'])
        links.append(f'<a href="{pre}{E(group["slug"])}/{E(p["slug"])}/">{E(p["title"])} <span aria-hidden="true">↗</span></a>')
    return ''.join(links)


def faq_page():
    pre='../'
    items = ''.join(f'''<details class="faq-item" {'open' if i == 0 else ''}><summary><span class="faq-number">{i+1:02d}</span><span>{E(faq['question'])}</span><span class="faq-plus" aria-hidden="true"></span></summary><p>{E(faq['answer'])}</p></details>''' for i, faq in enumerate(DATA['faq']))
    body = f'''<section class="subhero faq-hero"><div class="container"><div class="crumbs"><a href="{pre}">Inicio</a><span>/</span><strong>FAQ</strong></div><div class="eyebrow"><span class="eyebrow-line"></span> INFORMACIÓN</div><h1>Preguntas frecuentes<span class="gold-dot">.</span></h1><p>Información general sobre el propósito, la documentación y el funcionamiento de esta plataforma.</p></div></section>
      <section class="faq-section"><div class="container faq-layout"><div class="faq-aside"><span class="small-cap">UNA PLATAFORMA ABIERTA</span><h2>Claridad desde el primer documento.</h2><p>Las publicaciones distinguirán las propuestas de sus fuentes y el estado de preparación de cada texto.</p></div><div class="faq-list">{items}</div></div></section>'''
    folder=ROOT/'faq';folder.mkdir(exist_ok=True)
    (folder/'index.html').write_text(html_shell('Preguntas frecuentes', 'Respuestas a preguntas sobre Visión Venezuela, sus propuestas y documentos.', body, 1,'faq'), encoding='utf-8')


def main():
    main_page()
    faq_page()
    for section, item in ALL:
        item_page(section, item)
    (ROOT/'.nojekyll').touch(exist_ok=True)
    print(f'Sitio generado: {len(ALL)+2} páginas HTML')

if __name__ == '__main__':
    main()
