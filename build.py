#!/usr/bin/env python3
"""
one.design – HTML Präsentations-Generator
Konvertiert Markdown mit YAML-Frontmatter zu destination.one Präsentationen.
Version 0.11: Dark Mode (mode: dark), 14 neue Layouts, flache Flächen ohne Rahmen.
"""

import sys
import json
import re
import base64
import hashlib
import mimetypes
import urllib.parse as _up
from pathlib import Path
from typing import Dict, List, Any, Optional
import yaml

HERE = Path(__file__).parent

# ============================================================================
# KONFIGURATION
# ============================================================================

def load_brand() -> Dict[str, Any]:
    with open(HERE / "BRAND.json", encoding="utf-8") as f:
        return json.load(f)

BRAND = load_brand()

def load_neon_line_svg() -> str:
    svg_path = HERE / "neon-line.svg"
    if svg_path.exists():
        svg_b64 = base64.b64encode(svg_path.read_text().encode()).decode()
        return f"data:image/svg+xml;base64,{svg_b64}"
    return ""

NEON_LINE_SVG = load_neon_line_svg()

# ============================================================================
# MARKDOWN PARSER
# ============================================================================

DEFAULT_BADGE = 'one.design'  # wird in build_presentation mit dem Titel der Präsentation überschrieben

class MarkdownPresentation:
    """Markdown-Datei mit einem YAML-Block pro Folie"""

    def __init__(self, filepath: str):
        self.filepath = Path(filepath)
        self.slides: List[Dict[str, Any]] = []
        self.metadata: Dict[str, Any] = {}
        self._parse()

    def _parse(self):
        content = self.filepath.read_text(encoding='utf-8')
        sections = content.split('\n---\n')
        if sections:
            try:
                meta_text = sections[0]
                if meta_text.startswith('---\n'):
                    meta_text = meta_text[4:]
                self.metadata = yaml.safe_load(meta_text) or {}
            except Exception:
                self.metadata = {}
        for i in range(1, len(sections)):
            slide_text = sections[i].strip()
            if not slide_text:
                continue
            try:
                slide_data = yaml.safe_load(slide_text)
                if slide_data and isinstance(slide_data, dict):
                    self.slides.append(slide_data)
                else:
                    self.slides.append({'body': slide_text})
            except Exception:
                self.slides.append({'body': slide_text})

# ============================================================================
# PLATZHALTER-GRAFIKEN (wenn eine Datei in assets/ fehlt)
# ============================================================================

_PAL = [("#dcefa6", "#a6e4da"), ("#e6f5b8", "#b5ebe2"), ("#cfeaa0", "#9fe0d4"), ("#e2f2b0", "#aee6e8")]

def _svg_uri(svg: str) -> str:
    return "data:image/svg+xml," + _up.quote(svg.replace("\n", ""), safe="/:=' ").replace(" ", "%20")

def placeholder(kind: str, key: str = "") -> str:
    """Markenkonforme Platzhalter-Grafik als Data-URI. kind: photo | illu | chart | icon | person | mockup"""
    h = int(hashlib.md5((key or kind).encode()).hexdigest(), 16)
    c1, c2 = _PAL[h % len(_PAL)]
    g = f"<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='{c1}'/><stop offset='1' stop-color='{c2}'/></linearGradient></defs>"
    if kind == "photo":
        sx = 120 + (h >> 4) % 260
        hx = 60 + (h >> 8) % 200
        svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='600' height='800' viewBox='0 0 600 800' preserveAspectRatio='xMidYMid slice'>{g}"
               f"<rect width='600' height='800' fill='url(#g)'/>"
               f"<circle cx='{sx+120}' cy='230' r='85' fill='#ffffff' fill-opacity='0.75'/>"
               f"<path d='M0,800 L0,560 Q{hx+80},430 {hx+210},560 T520,520 L600,560 L600,800 Z' fill='#ffffff' fill-opacity='0.55'/>"
               f"<path d='M0,800 L0,660 Q{hx+140},560 {hx+300},680 T600,640 L600,800 Z' fill='#a8db20' fill-opacity='0.55'/></svg>")
    elif kind == "mockup":
        svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='1600' height='1000' viewBox='0 0 1600 1000'>{g}"
               f"<rect width='1600' height='1000' fill='url(#g)'/>"
               f"<text x='800' y='520' font-family='Fira Sans, Arial' font-size='72' font-weight='700' text-anchor='middle' fill='#000000'>Mockup folgt</text></svg>")
    elif kind == "illu":
        svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='900' height='900' viewBox='0 0 900 900'>{g}"
               f"<circle cx='500' cy='470' r='300' fill='url(#g)'/>"
               f"<path d='M120,640 C250,420 330,760 460,520 S700,300 800,420' fill='none' stroke='#000000' stroke-width='10' stroke-linecap='round'/>"
               f"<circle cx='800' cy='420' r='26' fill='#a8db20'/>"
               f"<text x='450' y='830' font-family='Fira Sans, Arial' font-size='44' font-weight='600' text-anchor='middle' fill='#000000'>Illustration folgt</text></svg>")
    elif kind == "chart":
        bars = [0.35, 0.55, 0.45, 0.8, 0.65, 0.95]
        parts = "".join(
            f"<rect x='{90+i*125}' y='{600-b*480}' width='80' height='{b*480}' fill='{'#a8db20' if i != 5 else '#00cfc0'}'/>"
            for i, b in enumerate(bars))
        svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='900' height='700' viewBox='0 0 900 700'>{parts}"
               f"<path d='M60,600 L860,600' stroke='#000000' stroke-width='6' stroke-linecap='round'/></svg>")
    elif kind == "chart_dark":
        bars = [0.35, 0.55, 0.45, 0.8, 0.65, 0.95]
        parts = "".join(
            f"<rect x='{90+i*125}' y='{600-b*480}' width='80' height='{b*480}' fill='{'#a8db20' if i != 5 else '#00cfc0'}'/>"
            for i, b in enumerate(bars))
        svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='900' height='700' viewBox='0 0 900 700'>{parts}"
               f"<path d='M60,600 L860,600' stroke='#ffffff' stroke-width='6' stroke-linecap='round'/></svg>")
    elif kind == "person":
        svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='400' height='400' viewBox='0 0 400 400'>{g}"
               f"<rect width='400' height='400' fill='url(#g)'/><circle cx='200' cy='160' r='70' fill='#ffffff' fill-opacity='0.8'/>"
               f"<path d='M60,400 Q200,230 340,400 Z' fill='#ffffff' fill-opacity='0.8'/></svg>")
    else:  # icon / badge
        svg = ("<svg xmlns='http://www.w3.org/2000/svg' width='120' height='120' viewBox='0 0 120 120'>"
               "<circle cx='60' cy='60' r='54' fill='#a8db20'/>"
               "<path d='M32,66 L52,86 L90,40' fill='none' stroke='#000000' stroke-width='9' stroke-linecap='round' stroke-linejoin='round'/></svg>")
    return _svg_uri(svg)

# Maximale Kantenlänge in Pixel je Bildart (Anzeigegröße auf der Folie + Reserve)
MAX_IMAGE_SIDE = {"icon": 320, "badge": 320, "illu": 1400, "photo": 1920,
                  "chart": 1600, "person": 640, "mockup": 1920}

def _shrink_image(f: Path, kind: str):
    """Verkleinert ein Bild passend zur Bildart. Gibt (Mime, Bytes) zurück oder None."""
    try:
        from PIL import Image
        import io
    except Exception:
        return None
    if f.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
        return None
    try:
        im = Image.open(f)
        im.load()
        limit = MAX_IMAGE_SIDE.get(kind, 1400)
        if max(im.size) > limit:
            im.thumbnail((limit, limit), Image.LANCZOS)
        has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        buf = io.BytesIO()
        if has_alpha:
            im.convert("RGBA").save(buf, "PNG", optimize=True)
            mime = "image/png"
        else:
            im.convert("RGB").save(buf, "JPEG", quality=90, optimize=True)
            mime = "image/jpeg"
        data = buf.getvalue()
        if len(data) >= f.stat().st_size:
            return None
        return mime, data
    except Exception:
        return None

def asset_src(kind: str, name: str) -> str:
    """Echte Datei aus assets/ (eingebettet), falls vorhanden – sonst Platzhalter."""
    if name:
        f = HERE / "assets" / name
        if f.is_file():
            mime = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
            data = None
            small = _shrink_image(f, kind)
            if small:
                mime, data = small
            if data is None:
                data = f.read_bytes()
            return f"data:{mime};base64," + base64.b64encode(data).decode("ascii")
    return placeholder(kind, name)

# ============================================================================
# RENDERER-BASIS
# ============================================================================

class SlideRenderer:
    """Basisklasse für alle Folien-Layouts"""

    @staticmethod
    def escape_html(text) -> str:
        return (str(text)
                .replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                .replace('"', '&quot;').replace("'", '&#39;'))

    @staticmethod
    def text(text) -> str:
        """Escaped Text; ein Zeilenumbruch im Markdown wird zum festen Umbruch (verhindert Waisenwörter)"""
        return SlideRenderer.escape_html(text).replace('\n', '<br>')

    @staticmethod
    def render_bullets(text: str) -> str:
        html = []
        for line in text.strip().split('\n'):
            line = line.strip()
            if line.startswith('- ') or line.startswith('* '):
                html.append(f'<li>{SlideRenderer.escape_html(line[2:].strip())}</li>')
        return '<ul>' + ''.join(html) + '</ul>' if html else ''

    @staticmethod
    def render_headline_with_highlight(text: str, highlight: Optional[str] = None) -> str:
        """Überschrift mit organischem Kreidestrich unter einem Schlüsselwort"""
        t = str(text)
        if highlight and highlight in t:
            parts = [SlideRenderer.text(p) for p in t.split(highlight, 1)]
            hl = SlideRenderer.escape_html(highlight)
            return f'<span class="kreide-underline">{hl}</span>'.join(parts)
        return SlideRenderer.text(t)

    def headline(self, data: Dict[str, Any], key: str = 'headline') -> str:
        return self.render_headline_with_highlight(data.get(key, ''), data.get('highlight'))

    def bullets_or_intro(self, data: Dict[str, Any]) -> str:
        """Fließtext (intro) und/oder Aufzählung (bullets: Liste)"""
        out = ''
        if data.get('intro'):
            out += f'<p class="intro">{self.text(data["intro"])}</p>'
        if data.get('bullets'):
            out += '<ul>' + ''.join(f'<li>{self.text(b)}</li>' for b in data['bullets']) + '</ul>'
        return out

    @staticmethod
    def render_cta_button(cta_link=None, cta_text=None) -> str:
        if cta_link and cta_text:
            return f'<a href="{SlideRenderer.escape_html(cta_link)}" class="cta-button">{SlideRenderer.escape_html(cta_text)}</a>'
        return ''

    @staticmethod
    def render_qr_code(qr_url: Optional[str] = None, as_replacement: bool = False) -> str:
        if not qr_url:
            return ''
        qr_data_url = f"https://api.qrserver.com/v1/create-qr-code/?size=240x240&data={qr_url}"
        size_class = "qr-replacement" if as_replacement else "qr-badge"
        return f'''
        <div class="qr-code-wrapper {size_class}">
            <img src="{qr_data_url}" alt="QR Code" class="qr-code">
        </div>
        '''

    def wrap(self, data: Dict[str, Any], css_class: str, inner: str) -> str:
        """Gemeinsamer Folienrahmen mit Badge (wird automatisch gesetzt)"""
        badge_text = data.get('badge', DEFAULT_BADGE)
        long_cls = ' long' if len(str(data.get('headline', ''))) > 50 else ''
        return (f'<section class="slide {css_class}{long_cls}">'
                f'<div class="badge-label">{self.escape_html(badge_text)}</div>{inner}</section>')

    def render(self, data: Dict[str, Any]) -> str:
        raise NotImplementedError

# ============================================================================
# BESTEHENDE LAYOUTS (unverändert in Aufbau und Klassen)
# ============================================================================

class TitleSlideRenderer(SlideRenderer):
    """Titelfolie: Überschrift + Illustration (illustration_position: left | right). Mit qr_code liegt der Code unten rechts auf der Illustration."""
    css_class = 'title-slide'

    def render(self, data):
        illustration = data.get('illustration', '')
        qr_code = data.get('qr_code', None)
        illu_html = ''
        if illustration:
            img = f'<img src="{asset_src("illu", illustration)}" alt="" class="title-illu">'
            qr = self.render_qr_code(qr_code) if qr_code else ''
            illu_html = f'<div class="illu-qr">{img}{qr}</div>'
        elif qr_code:
            illu_html = self.render_qr_code(qr_code, as_replacement=True)
        kicker = f'<p class="kicker">{self.text(data["label"])}</p>' if data.get('label') else ''
        sub = f'<p class="subline">{self.text(data.get("subline", ""))}</p>' if data.get('subline') else ''
        inner = f'''
        <div class="title-content">
            {kicker}<h1>{self.headline(data)}</h1>
            {sub}
            {self.render_cta_button(data.get('cta_link'), data.get('cta_text'))}
        </div>
        <div class="title-illu-container">{illu_html}</div>
        '''
        extra = (' has-illu' if illustration else '') + (' has-qr' if illustration and qr_code else '')
        extra += ' flip' if data.get('illustration_position') == 'left' else ''
        return self.wrap(data, f"{self.css_class}{extra}", inner)

class WidePhotosRenderer(SlideRenderer):
    def render(self, data):
        photos = data.get('photos', [])
        photo_html = ''.join(
            f'<img src="{asset_src("photo", p.get("path", ""))}" alt="" class="photo" '
            f'style="transform: rotate({p.get("rotate", 0)}deg);">' for p in photos)
        qr_html = self.render_qr_code(data.get('qr_code')) if photos and data.get('qr_code') else ''
        photos_div = f'<div class="photos-collage">{photo_html}{qr_html}</div>'
        text_div = f'''
        <div class="text-col">
            <h2>{self.headline(data)}</h2>
            <p class="intro">{self.text(data.get('intro', ''))}</p>
            {self.render_cta_button(data.get('cta_link'), data.get('cta_text'))}
        </div>'''
        flip = data.get('image_position', 'right') == 'left'
        return self.wrap(data, 'wide-photos flip' if flip else 'wide-photos',
                         photos_div + text_div if flip else text_div + photos_div)

class ChartTextRenderer(SlideRenderer):
    """Diagramm + Text. Dunkel: chart_image_dark (eigene Datei) oder automatische Aufhellung"""
    def render(self, data):
        chart_image = data.get('chart_image', '')
        chart_html = ''
        if chart_image:
            cls = 'chart-image'
            if data.get('_dark'):
                dname = data.get('chart_image_dark', '')
                if dname:
                    src, cls = asset_src("chart", dname), cls + ' dark-native'
                elif (HERE / "assets" / chart_image).is_file():
                    src = asset_src("chart", chart_image)
                else:
                    src, cls = placeholder("chart_dark", chart_image), cls + ' dark-native'
            else:
                src = asset_src("chart", chart_image)
            chart_html = f'<img src="{src}" alt="Chart" class="{cls}">'
        qr_html = self.render_qr_code(data.get('qr_code')) if chart_image and data.get('qr_code') else ''
        text_div = f'''
        <div class="chart-text-content">
            <div class="big-number">{self.escape_html(data.get('number', ''))}</div>
            <h2>{self.headline(data)}</h2>
            {f'<p class="subtext">{self.text(data["subtext"])}</p>' if data.get('subtext') else ''}
            {self.render_cta_button(data.get('cta_link'), data.get('cta_text'))}
        </div>'''
        chart_div = f'<div class="chart-col">{chart_html}{qr_html}</div>'
        left = data.get('chart_position', 'left') == 'left'
        return self.wrap(data, 'chart-text' if left else 'chart-text flip',
                         chart_div + text_div if left else text_div + chart_div)

class TeamGridRenderer(SlideRenderer):
    """Überschrift links (1/3), Personen als runde Porträts rechts (2/3). people_position: left | right"""
    def render(self, data):
        people = ''
        plist = data.get('people', [])
        for p in plist:
            image = p.get('image', '')
            img_tag = f'<img src="{asset_src("person", image)}" alt="{self.escape_html(p.get("name", ""))}" class="person-photo">' if image else ''
            people += f'''
            <div class="person">{img_tag}
                <p class="person-name">{self.escape_html(p.get('name', ''))}</p>
                <p class="person-title">{self.escape_html(p.get('title', ''))}</p>
            </div>'''
        illu = f'<img src="{asset_src("illu", data["illustration"])}" alt="" class="team-illu">' if data.get('illustration') else ''
        qr_html = self.render_qr_code(data.get('qr_code')) if data.get('qr_code') else ''
        head = f'''<div class="team-head"><h2>{self.headline(data)}</h2>{illu}
            {self.render_cta_button(data.get('cta_link'), data.get('cta_text'))}{qr_html}</div>'''
        grid = f'<div class="people-grid" style="--cc:{1 if len(plist) == 1 else 2 if len(plist) <= 4 else 3 if len(plist) <= 6 else 4}">{people}</div>'
        flip = data.get('people_position', 'right') == 'left'
        return self.wrap(data, 'team-grid flip' if flip else 'team-grid', grid + head if flip else head + grid)

class ThreeColumnsRenderer(SlideRenderer):
    def render(self, data):
        cols = ''
        for col in data.get('columns', []):
            icon = col.get('icon', '')
            icon_tag = f'<img src="{asset_src("icon", icon)}" alt="" class="column-icon">' if icon else ''
            items = ''.join(f'<li>{self.text(i)}</li>' for i in col.get('items', []))
            cols += f'''
            <div class="column">{icon_tag}
                <h3>{self.text(col.get('title', ''))}</h3>
                <ul>{items}</ul>
            </div>'''
        qr_html = self.render_qr_code(data.get('qr_code')) if data.get('qr_code') else ''
        inner = f'''
        <h2>{self.headline(data)}</h2>
        <div class="columns-container">{cols}</div>
        {self.render_cta_button(data.get('cta_link'), data.get('cta_text'))}{qr_html}'''
        return self.wrap(data, 'three-columns', inner)

class _PhotoTextMixin:
    def photo_text(self, data, css='photo-text'):
        if not (data.get('headline') or data.get('intro')):
            return ''
        return f'''
        <div class="{css}">
            <h2>{self.headline(data)}</h2>
            <p class="intro">{self.text(data.get('intro', ''))}</p>
        </div>'''

class FullPhotoRenderer(_PhotoTextMixin, SlideRenderer):
    """Foto füllt die ganze Folie, Text liegt auf einer Box. box_position: bottom-left | bottom-right | top-left | top-right"""
    POS = {'bottom-left': 'bl', 'bottom-right': 'br', 'top-left': 'tl', 'top-right': 'tr'}

    def render(self, data):
        photos = data.get('photos', [])
        p = photos[0] if photos else {}
        img = (f'<img src="{asset_src("photo", p.get("path", ""))}" alt="" class="full-photo-img" '
               f'style="transform: rotate({p.get("rotate", 0)}deg);">')
        box = ''
        if data.get('headline') or data.get('intro'):
            intro = f'<p class="intro">{self.text(data["intro"])}</p>' if data.get('intro') else ''
            pos = self.POS.get(str(data.get('box_position', 'bottom-left')), 'bl')
            box = f'<div class="photo-box {pos}"><h2>{self.headline(data)}</h2>{intro}</div>'
        return self.wrap(data, 'full-photo', f'<div class="photos-full">{img}</div>{box}')

class PhotoGridRenderer(_PhotoTextMixin, SlideRenderer):
    def render(self, data):
        photos = data.get('photos', [])
        tiles = ''.join(
            f'<div class="grid-photo"><img src="{asset_src("photo", p.get("path", ""))}" alt="" '
            f'style="transform: rotate({p.get("rotate", 0)}deg);"></div>' for p in photos)
        cols = min(4, max(2, len(photos)))
        grid = f'<div class="photos-grid grid-cols-{cols}">{tiles}</div>'
        return self.wrap(data, 'photo-grid', self.photo_text(data) + grid)

class PhotoTopRenderer(_PhotoTextMixin, SlideRenderer):
    """Veraltet: wird wie `split` mit Foto gebaut (siehe SplitRenderer)"""
    def render(self, data):
        d = dict(data)
        if d.get('photos'):
            d['photo'] = d['photos'][0].get('path', '') if isinstance(d['photos'][0], dict) else d['photos'][0]
        return SplitRenderer().render(d)

# ============================================================================
# NEUE LAYOUTS (0.11)
# ============================================================================

def _img(kind: str, name: str, cls: str, alt: str = '') -> str:
    return f'<img src="{asset_src(kind, name)}" alt="{SlideRenderer.escape_html(alt)}" class="{cls}">'

def _items(data: Dict[str, Any], key: str) -> List[Dict[str, Any]]:
    """Listeneinträge als Dict normalisieren: 'Text' wird zu {'title': 'Text'}"""
    out = []
    for it in data.get(key, []) or []:
        out.append(it if isinstance(it, dict) else {'title': str(it)})
    return out

class ChapterRenderer(SlideRenderer):
    """Kapitelfolie = split mit großer Überschrift"""
    def render(self, data):
        return SplitRenderer().render({'size': 'large', **data})

class ClosingRenderer(SlideRenderer):
    """Schlussfolie = split mit großer Überschrift"""
    def render(self, data):
        return SplitRenderer().render({'size': 'large', **data})

class PollRenderer(TitleSlideRenderer):
    """Umfrage-Folie: nur die Frage, zwei Zeilen (Umbruch mit \\n)"""
    css_class = 'title-slide poll'

class SplitRenderer(SlideRenderer):
    """Bild und Text 50/50. Bild: illustration oder photo. image_position: left | right. size: large für Kapitel- und Schlussfolien. label: kleine Zeile in Farbe"""
    def render(self, data):
        if data.get('photo'):
            media = f'<div class="split-photo">{_img("photo", data["photo"], "split-photo-img")}</div>'
        else:
            media = f'<div class="illu-box">{_img("illu", data.get("illustration", ""), "split-illu")}</div>'
        d2 = dict(data)
        d2.setdefault('intro', data.get('subline', ''))
        kicker = f'<p class="kicker">{self.text(data["label"])}</p>' if data.get('label') else ''
        text = f'<div class="split-text">{kicker}<h2>{self.headline(data)}</h2>{self.bullets_or_intro(d2)}</div>'
        cls = 'split' + (' large' if data.get('size') == 'large' else '')
        left = data.get('image_position', 'right') == 'left'
        return self.wrap(data, cls + (' flip' if left else ''), media + text if left else text + media)

class CardsRenderer(SlideRenderer):
    """Zwei bis drei Karten, senkrecht versetzt, mit Badge. accent: true färbt eine Karte im Verlauf"""
    def render(self, data):
        cards = ''
        for c in _items(data, 'cards')[:3]:
            badge = f'<span class="badge-disc">{_img("badge", c["badge"], "card-badge")}</span>' if c.get('badge') else ''
            text = f'<p>{self.text(c["text"])}</p>' if c.get('text') else ''
            cards += (f'<div class="card{" accent" if c.get("accent") else ""}">{badge}'
                      f'<h3>{self.text(c.get("title", ""))}</h3>{text}</div>')
        return self.wrap(data, 'cards-slide', f'<h2>{self.headline(data)}</h2><div class="cards-row">{cards}</div>')

class CirclesRenderer(SlideRenderer):
    """Bis zu vier versetzte Kreise mit Stichwort und kurzem Text"""
    def render(self, data):
        circles = ''
        for i, c in enumerate(_items(data, 'items')[:4]):
            badge = f'<span class="badge-disc">{_img("badge", c["badge"], "card-badge")}</span>' if c.get('badge') else ''
            text = f'<p>{self.text(c["text"])}</p>' if c.get('text') else ''
            acc = ' accent' if data.get('accent') == i + 1 or c.get('accent') else ''
            circles += f'<div class="circ{acc}">{badge}<h3>{self.text(c.get("title", ""))}</h3>{text}</div>'
        return self.wrap(data, 'circles-slide', f'<h2>{self.headline(data)}</h2><div class="circ-row">{circles}</div>')

class NumbersRenderer(SlideRenderer):
    """Große Zahlen; die Zahl ist farbig, die Einheit (z. B. %) normal"""
    def render(self, data):
        cells = ''
        for it in _items(data, 'items')[:4]:
            m = re.match(r'^([\d.,]+)\s*(.*)$', str(it.get('number', it.get('title', ''))))
            num, unit = (m.group(1), m.group(2)) if m else (str(it.get('number', '')), '')
            unit_html = f'<span class="unit">{self.escape_html(unit)}</span>' if unit else ''
            cells += (f'<div class="num"><div class="num-big"><span class="nv">{self.escape_html(num)}</span>{unit_html}</div>'
                      f'<p>{self.text(it.get("label", it.get("text", "")))}</p></div>')
        return self.wrap(data, 'numbers-slide', f'<h2>{self.headline(data)}</h2><div class="num-row">{cells}</div>')

class StatementRenderer(SlideRenderer):
    """Zentrierte Aussage mit kleiner Illustration"""
    def render(self, data):
        illu = _img("illu", data['illustration'], "statement-illu") if data.get('illustration') else ''
        sub = f'<p class="subline">{self.text(data["subline"])}</p>' if data.get('subline') else ''
        return self.wrap(data, 'statement', f'<div class="illu-box">{illu}</div><h1>{self.headline(data)}</h1>{sub}')

class StepsRenderer(SlideRenderer):
    """Treppe (2/3) neben dem Text (1/3). text_position: right | left"""
    def render(self, data):
        steps = _items(data, 'steps')[:5]
        n = len(steps)
        html = ''
        for i, st in enumerate(steps):
            h = 46 + i * (54 // (n - 1) if n > 1 else 0)
            text = f'<p>{self.text(st["text"])}</p>' if st.get('text') else ''
            html += (f'<div class="step{" accent" if st.get("accent") else ""}" style="height:{h}%">'
                     f'<span class="step-nr">{i + 1}</span><h3>{self.text(st.get("title", ""))}</h3>{text}</div>')
        d2 = dict(data); d2.setdefault('intro', data.get('subline', ''))
        text = f'<div class="side-text"><h2>{self.headline(data)}</h2>{self.bullets_or_intro(d2)}</div>'
        row = f'<div class="steps-row">{html}</div>'
        left = data.get('text_position', 'right') == 'left'
        return self.wrap(data, 'steps-slide' + (' flip' if left else ''), text + row if left else row + text)

class ProcessRenderer(SlideRenderer):
    """Vorher / Nachher: zwei Prozess-Reihen untereinander, die zweite im Akzent"""
    def row(self, block: Dict[str, Any], css: str) -> str:
        steps = block.get('steps', [])
        boxes = '<span class="arrow">→</span>'.join(f'<div class="pbox">{self.text(s)}</div>' for s in steps)
        return f'<div class="prow {css}"><div class="plabel">{self.text(block.get("title", ""))}</div><div class="pboxes">{boxes}</div></div>'

    def render(self, data):
        rows = self.row(data.get('before', {}), 'before') + self.row(data.get('after', {}), 'after accent')
        return self.wrap(data, 'process-slide', f'<h2>{self.headline(data)}</h2>{rows}')

class ListRenderer(SlideRenderer):
    """Nummerierte Zeilen in verschiedenen Grüntönen neben dem Text. text_position: left | right"""
    def render(self, data):
        rows = ''
        for i, it in enumerate(_items(data, 'items')[:6], 1):
            text = f'<p>{self.text(it["text"])}</p>' if it.get('text') else ''
            rows += f'<div class="lrow"><span class="lnr">{i:02d}</span><div><h3>{self.text(it.get("title", ""))}</h3>{text}</div></div>'
        d2 = dict(data); d2.setdefault('intro', data.get('subline', ''))
        text = f'<div class="side-text"><h2>{self.headline(data)}</h2>{self.bullets_or_intro(d2)}</div>'
        lst = f'<div class="lrows">{rows}</div>'
        right = data.get('text_position', 'left') == 'right'
        return self.wrap(data, 'list-slide' + (' flip' if right else ''), lst + text if right else text + lst)

class LaptopRenderer(SlideRenderer):
    """Laptop-Mockup mit Screenshot (einzige Form mit abgerundeten Ecken)"""
    def render(self, data):
        shot = _img("mockup", data.get('screenshot', ''), "laptop-shot")
        laptop = f'<div class="laptop"><div class="laptop-screen">{shot}</div><div class="laptop-base"></div></div>'
        text = f'<div class="split-text"><h2>{self.headline(data)}</h2>{self.bullets_or_intro(data)}</div>'
        left = data.get('image_position', 'right') == 'left'
        return self.wrap(data, 'laptop-slide flip' if left else 'laptop-slide', laptop + text if left else text + laptop)

class PortraitRenderer(SlideRenderer):
    """Rundes Porträt; Name und Rolle stehen unter dem Bild. image_position: left | right"""
    def render(self, data):
        img = _img("person", data.get('image', ''), "portrait-img", data.get('name', ''))
        role = f'<p class="person-title">{self.text(data["role"])}</p>' if data.get('role') else ''
        who = f'<p class="person-name">{self.escape_html(data.get("name", ""))}</p>{role}'
        quote = f'<h2>{self.headline(data)}</h2>' if data.get('headline') else ''
        col = f'<div class="portrait-col">{img}{who}</div>'
        text = f'<div class="split-text">{quote}{self.bullets_or_intro(data)}</div>'
        right = data.get('image_position', 'left') == 'right'
        return self.wrap(data, 'portrait' + (' flip' if right else ''), text + col if right else col + text)

class WallRenderer(SlideRenderer):
    """Foto- oder Social-Wall, bis zu acht Kacheln. Spalten richten sich nach der Anzahl (1, 2, 3 | 4 = 2x2 | 5, 6 = 3 Spalten | 7, 8 = 4 Spalten); eine unvollständige letzte Reihe wird zentriert. Mit columns lässt sich das überschreiben."""
    AUTO = {1: 1, 2: 2, 3: 3, 4: 2, 5: 3, 6: 3, 7: 4, 8: 4}

    def render(self, data):
        photos = data.get('photos', [])[:8]
        n = len(photos)
        cols = int(data.get('columns', self.AUTO.get(n, 4)))
        rest = n % cols
        tiles = ''
        for i, p in enumerate(photos):
            name = p.get("path", "") if isinstance(p, dict) else p
            style = f' style="grid-column: {cols - rest + 1 + 2 * (i - (n - rest))} / span 2"' if rest and i >= n - rest else ''
            tiles += f'<div class="wall-tile"{style}>{_img("photo", name, "wall-img")}</div>'
        head = f'<h2>{self.headline(data)}</h2>' if data.get('headline') else ''
        return self.wrap(data, 'wall-slide', f'{head}<div class="wall" style="--c:{2 * cols}">{tiles}</div>')

# ============================================================================
# RENDERER-FACTORY
# ============================================================================

RENDERERS = {
    # bestehend
    'title': TitleSlideRenderer, 'wide_photos': WidePhotosRenderer, 'chart_text': ChartTextRenderer,
    'team_grid': TeamGridRenderer, 'three_columns': ThreeColumnsRenderer, 'full_photo': FullPhotoRenderer,
    'photo_grid': PhotoGridRenderer, 'photo_top': PhotoTopRenderer,
    # neu in 0.11
    'chapter': ChapterRenderer, 'split': SplitRenderer, 'cards': CardsRenderer, 'circles': CirclesRenderer,
    'numbers': NumbersRenderer, 'statement': StatementRenderer, 'steps': StepsRenderer,
    'process': ProcessRenderer, 'list': ListRenderer, 'laptop': LaptopRenderer, 'portrait': PortraitRenderer,
    'poll': PollRenderer, 'wall': WallRenderer, 'closing': ClosingRenderer,
}

def get_renderer(layout_type: str) -> SlideRenderer:
    return RENDERERS.get(layout_type, TitleSlideRenderer)()

# ============================================================================
# HTML-VORLAGE (Grundstil, unverändert aus 0.10) + 0.11-ERGÄNZUNGEN
# ============================================================================

HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fira+Sans:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<style>
:root {{
    --primary: {primary_color};
    --secondary: {secondary_color};
    --bg: #ffffff;
    --text: #000000;
    --u: min(calc(100vw / 1920), calc(100vh / 1080));
}}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: '{font_family}'; background: var(--bg); color: var(--text); margin: 0; overflow: hidden; }}
.presentation {{
    width: 100%; height: 100vh; background: #e8ebe8; display: flex; flex-direction: column;
    overflow-y: scroll; scroll-snap-type: y mandatory;
}}
.slide {{
    width: calc(1920 * var(--u)); height: calc(1080 * var(--u));
    margin: calc((100vh - 1080 * var(--u)) / 2) auto; background: #ffffff; flex-shrink: 0;
    padding: {padding}; display: flex; flex-direction: column; justify-content: space-between;
    position: relative; scroll-snap-align: center; scroll-snap-stop: always; overflow: hidden;
}}
.slide::before {{
    content: ''; position: absolute; border-radius: 50%;
    background: linear-gradient(135deg, #dcefa6 0%, #c3ebc4 45%, #a6e4da 100%);
    z-index: 0; pointer-events: none;
}}
.slide:nth-child(1)::before {{ width: 800px; height: 800px; opacity: 0.5; bottom: -150px; right: -200px; }}
.slide:nth-child(2)::before {{ width: 850px; height: 850px; opacity: 0.5; top: -300px; left: -250px; }}
.slide:nth-child(3)::before {{ width: 780px; height: 780px; opacity: 0.5; top: -200px; right: -150px; }}
.slide:nth-child(4)::before {{ width: 900px; height: 900px; opacity: 0.45; bottom: -350px; left: -300px; }}
.slide:nth-child(5)::before {{ width: 750px; height: 750px; opacity: 0.5; top: -100px; right: -100px; }}
.slide:nth-child(6)::before {{ width: 820px; height: 820px; opacity: 0.5; bottom: -200px; left: -180px; }}
.slide:nth-child(7)::before {{ width: 790px; height: 790px; opacity: 0.5; top: -250px; left: -150px; }}
.slide:nth-child(8)::before {{ width: 870px; height: 870px; opacity: 0.45; bottom: -100px; right: -250px; }}
.slide:nth-child(n+9)::before {{ width: 800px; height: 800px; opacity: 0.5; top: -180px; left: -200px; }}

.badge-label {{
    position: absolute; bottom: 2rem; right: 2rem; display: flex; align-items: center; gap: 1.25rem;
    font-size: 28px; font-weight: 600; color: #000000; white-space: nowrap; z-index: 50; pointer-events: none;
}}
.badge-label::before {{ content: ''; width: 100px; height: 100px; border-radius: 50%; background: var(--primary); flex-shrink: 0; }}
.slide-number {{
    position: absolute; bottom: 2rem; left: 2rem; font-size: 24px; font-weight: 600; color: #555555;
    z-index: 50; pointer-events: none;
}}
.slide:first-child .slide-number {{ display: none; }}
.slide:first-child .badge-label {{ display: none; }}
.slide > *:not(.badge-label):not(.slide-number) {{ position: relative; z-index: 1; }}

.title-illu-container, .team-illu-col, .chart-image, .column-icon {{ mix-blend-mode: multiply; }}
.slide > .columns-container {{ z-index: auto !important; }}

h1 {{ font-size: {h1_size}; font-weight: {h1_weight}; margin-bottom: 20px; }}
h2 {{ font-size: {h2_size}; font-weight: {h2_weight}; margin-bottom: 20px; }}
h3 {{ font-size: 44px; font-weight: 700; }}
p {{ font-size: {body_size}; line-height: 1.4; }}
.subline {{ font-size: {intro_size}; line-height: 1.3; margin-top: 24px; color: #000000; }}
.intro {{ font-size: {intro_size}; line-height: 1.3; margin-bottom: 30px; }}

.title-slide {{ display: grid; grid-template-columns: 1.8fr 1fr; gap: 60px; align-items: center; }}
.title-content h1 {{ font-size: 108px; font-weight: 900; line-height: 1.2; text-wrap: balance; }}
.title-illu-container {{ display: flex; justify-content: center; align-items: center; }}
.title-illu {{ max-width: 100%; max-height: 600px; }}
.title-slide.has-illu {{ padding-right: 0; grid-template-columns: 1.25fr 1fr; gap: 20px; }}
.title-slide.has-illu .title-illu-container {{ justify-content: flex-end; align-self: stretch; }}
.title-slide.has-illu .title-illu {{ max-height: 100%; max-width: 100%; object-fit: contain; object-position: right center; }}

.wide-photos {{ display: grid; grid-template-columns: 1fr 1fr; gap: 80px; align-items: center; }}
.wide-photos.flip .photos-collage {{ order: 1; }}
.wide-photos.flip .text-col {{ order: 2; }}
.text-col h2 {{ font-size: 108px; font-weight: 900; line-height: 1.1; margin-bottom: 40px; }}
.photos-collage {{ position: relative; height: 600px; display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; }}
.photos-collage .photo {{ width: 100%; height: 100%; object-fit: cover; }}

.chart-text {{ display: grid; grid-template-columns: 1fr 1fr; gap: 80px; align-items: center; }}
.chart-text.flip .chart-col {{ order: 2; }}
.chart-text.flip .chart-text-content {{ order: 1; }}
.chart-col {{ display: flex; justify-content: center; align-items: center; }}
.chart-image {{ max-width: 100%; max-height: 700px; }}
.chart-text-content h2 {{ font-size: 88px; line-height: 1.15; margin-bottom: 30px; }}
.big-number {{ font-size: 180px; font-weight: 900; color: #000000; line-height: 1; margin: 40px 0; }}
.chart-text-content .subtext {{ font-size: 28px; color: #666; }}

.team-grid {{ display: grid; grid-template-columns: 300px 1fr; gap: 80px; }}
.team-illu-col {{ display: flex; justify-content: center; align-items: flex-start; }}
.team-illu {{ max-width: 250px; max-height: 600px; }}
.team-people h2 {{ font-size: 108px; font-weight: 900; margin-bottom: 60px; }}
.people-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 40px; }}
.person {{ text-align: center; }}
.person-photo {{ width: 100%; aspect-ratio: 1; border-radius: 50%; object-fit: cover; margin-bottom: 20px; }}
.person-name {{ font-size: 24px; font-weight: 700; margin-bottom: 8px; }}
.person-title {{ font-size: 18px; color: #666; }}

.three-columns {{ justify-content: center; padding-bottom: 200px; }}
.three-columns h2 {{ font-size: 108px; font-weight: 900; margin-bottom: 80px; }}
.columns-container {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 60px; }}
.column {{ padding: 30px; }}
.column-icon {{ width: 120px; height: 120px; margin-bottom: 30px; }}
.column h3 {{ font-size: 44px; margin-bottom: 30px; }}
.column ul {{ list-style: none; }}
.column li {{ font-size: 28px; line-height: 1.6; margin-bottom: 20px; padding-left: 30px; position: relative; }}
.column li:before {{ content: "▸"; position: absolute; left: 0; color: var(--primary); font-size: 24px; }}

.kreide-underline {{ position: relative; display: inline-block; text-decoration: none; isolation: isolate; }}
.kreide-underline::after {{
    content: ""; position: absolute; left: -0.04em; right: -0.04em; bottom: -0.16em; height: 0.3em;
    background-image: url("data:image/svg+xml,%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%20300%2040'%20preserveAspectRatio='none'%3E%3Cdefs%3E%3Cfilter%20id='r'%20x='-5%25'%20y='-30%25'%20width='110%25'%20height='160%25'%3E%3CfeTurbulence%20type='fractalNoise'%20baseFrequency='0.09%200.35'%20numOctaves='3'%20seed='4'%20result='n'/%3E%3CfeDisplacementMap%20in='SourceGraphic'%20in2='n'%20scale='9'%20xChannelSelector='R'%20yChannelSelector='G'/%3E%3C/filter%3E%3C/defs%3E%3Cpath%20filter='url%28%23r%29'%20fill='%23b4f000'%20d='M4%2C14.6%20L22%2C8.1%20L58%2C8.9%20L95%2C2.7%20L140%2C6.8%20L186%2C3.5%20L232%2C10.9%20L272%2C10.2%20L296%2C17.4%20L293%2C27.0%20L298%2C34.7%20L262%2C35.0%20L226%2C28.3%20L184%2C31.4%20L142%2C24.8%20L98%2C30.7%20L56%2C27.0%20L24%2C32.0%20L6%2C29.5%20L9%2C22.2%20Z'/%3E%3C/svg%3E");
    background-repeat: no-repeat; background-size: 100% 100%; pointer-events: none; z-index: -1;
}}

.cta-button {{
    display: inline-block; background-color: var(--primary); color: #000000; padding: 12px 28px;
    text-decoration: none; font-weight: 700; font-size: 18px; margin-top: 20px;
    transition: background-color 0.3s ease; border: none; cursor: pointer;
}}
.cta-button:hover {{ background-color: var(--secondary); }}

.qr-code-wrapper {{ position: relative; }}
.qr-code-wrapper.qr-badge {{
    position: absolute; bottom: 20px; right: 20px; width: 240px; height: 240px;
    background: linear-gradient(135deg, #dcefa6, #a6e4da); padding: 8px;
}}
.qr-code-wrapper.qr-replacement {{ width: 480px; height: 480px; margin: 0 auto; }}
.qr-code {{ width: 100%; height: 100%; background: white; }}

.slide.full-photo {{ padding: 0; display: flex; flex-direction: column; }}
.photos-full {{ flex: 1; overflow: hidden; display: flex; align-items: center; justify-content: center; }}
.full-photo-img {{ width: 100%; height: 100%; object-fit: cover; }}
.slide.full-photo .photo-text {{ padding: calc(60 * var(--u)) calc(120 * var(--u)); background: white; }}

.slide.photo-grid {{ display: flex; flex-direction: column; gap: calc(30 * var(--u)); }}
.photos-grid {{ display: grid; gap: calc(20 * var(--u)); flex: 1; }}
.grid-cols-2 {{ grid-template-columns: 1fr 1fr; }}
.grid-cols-3 {{ grid-template-columns: 1fr 1fr 1fr; }}
.grid-cols-4 {{ grid-template-columns: 1fr 1fr 1fr 1fr; }}
.grid-photo {{ overflow: hidden; display: flex; align-items: center; justify-content: center; background: #f5f5f5; }}
.grid-photo img {{ max-width: 100%; max-height: 100%; width: auto; height: auto; object-fit: contain; }}

.slide.photo-top {{ display: flex; flex-direction: column; gap: calc(40 * var(--u)); }}
.photos-top {{ flex: 0.6; overflow: hidden; display: flex; align-items: center; justify-content: center; }}
.photo-top-image {{ max-width: 100%; max-height: 100%; width: auto; height: auto; object-fit: contain; }}
.photo-text-bottom {{ flex: 0.4; }}

ul {{ list-style: none; padding-left: 0; }}
ul li {{ font-size: {bullet_size}; line-height: 1.6; margin-bottom: 15px; padding-left: 30px; position: relative; }}
ul li:before {{ content: "▸"; position: absolute; left: 0; color: var(--primary); }}
</style>
</head>
<body>
<div class="presentation">
{slides_html}
</div>
<script>
// Tastatursteuerung: Pfeiltasten wechseln Folie für Folie
(function() {{
    const deck = document.querySelector('.presentation');
    const slides = () => deck.querySelectorAll('.slide');
    const current = () => Math.round(deck.scrollTop / deck.clientHeight);
    const go = (i) => {{
        const n = slides().length;
        const t = Math.max(0, Math.min(n - 1, i));
        deck.scrollTo({{ top: t * deck.clientHeight, behavior: 'smooth' }});
    }};
    document.addEventListener('keydown', (e) => {{
        if (e.metaKey || e.ctrlKey || e.altKey) return;
        const k = e.key;
        if (k === 'ArrowDown' || k === 'ArrowRight' || k === 'PageDown' || (k === ' ' && !e.shiftKey)) {{
            e.preventDefault(); go(current() + 1);
        }} else if (k === 'ArrowUp' || k === 'ArrowLeft' || k === 'PageUp' || (k === ' ' && e.shiftKey)) {{
            e.preventDefault(); go(current() - 1);
        }} else if (k === 'Home') {{
            e.preventDefault(); go(0);
        }} else if (k === 'End') {{
            e.preventDefault(); go(slides().length - 1);
        }}
    }});
    window.addEventListener('load', () => window.focus());
    document.addEventListener('click', () => window.focus());
}})();
</script>
</body>
</html>
'''

# Ergänzungen ab 0.11 (kein .format, daher einfache Klammern). Steht nach dem Grundstil und gewinnt bei gleicher Spezifität.
# Regeln: keine Rahmen, keine runden Ecken (Ausnahme: Laptop und Porträt), Flächen sind Töne, keine Linien.
EXTRA_CSS = '''
:root { --accent-from: #93c01c; --accent-to: #02ce9b; --dark-from: #0a6156; --dark-to: #022521;
        --card: rgba(168,219,32,0.16); --card-dark: rgba(255,255,255,0.09); }
.slide { text-wrap: pretty; }
h1, h2, h3 { text-wrap: balance; }
:is(.split, .cards-slide, .circles-slide, .numbers-slide, .steps-slide, .process-slide, .list-slide, .laptop-slide, .portrait, .wall-slide) h2 { font-size: 72px; font-weight: 800; line-height: 1.1; }

/* ---------- Dark Mode (mode: dark) ---------- */
.slide.dark { background: linear-gradient(135deg, var(--dark-from) 0%, var(--dark-to) 100%); color: #ffffff; }
.slide.dark::before { background: linear-gradient(135deg, var(--accent-from), var(--accent-to)); opacity: 0.45; }
.slide.dark .badge-label { color: #ffffff; }
.slide.dark .slide-number { color: rgba(255,255,255,0.7); }
.slide.dark .subtext, .slide.dark .person-title { color: rgba(255,255,255,0.78); }
.slide.dark .subline { color: #ffffff; }
.slide.dark .qr-code-wrapper.qr-badge { background: var(--card-dark); }
/* Freistehende Illustrationen: Linie wird weiß, Verlauf bleibt */
.slide.dark :is(.title-illu-container, .team-illu-col, .illu-box) { mix-blend-mode: screen; }
.slide.dark :is(.title-illu, .team-illu, .split-illu, .statement-illu) { filter: invert(1) hue-rotate(180deg); }
.slide.dark :is(.chart-image, .column-icon) { mix-blend-mode: screen; filter: invert(1) hue-rotate(180deg); }
/* Badges behalten schwarze Linien: sie liegen auf einer Verlaufsscheibe */
.slide.dark .badge-label::before { mix-blend-mode: normal; }
.badge-disc { display: inline-block; }
.slide.dark .badge-disc { width: 150px; height: 150px; border-radius: 50%;
    background: linear-gradient(135deg, var(--accent-from), var(--accent-to)); }
.slide.dark .badge-disc .card-badge { width: 100%; height: 100%; mix-blend-mode: multiply; }
.card-badge { width: 130px; height: 130px; object-fit: contain; mix-blend-mode: multiply; }

/* ---------- Gemeinsames ---------- */
.illu-box { display: flex; align-items: center; justify-content: center; mix-blend-mode: multiply; }
.slide.dark .illu-box { mix-blend-mode: screen; }
.slide :is(.split-illu, .statement-illu) { max-width: 100%; max-height: 100%; object-fit: contain; }
.card, .circ, .step, .pbox, .lrow, .num { background: var(--card); }
.slide.dark :is(.card, .circ, .step, .pbox, .lrow, .num) { background: var(--card-dark); }
.card.accent, .circ.accent, .step.accent, .prow.accent .pbox {
    background: linear-gradient(135deg, var(--accent-from), var(--accent-to)); color: #000000; }
.slide.dark :is(.card.accent, .circ.accent, .step.accent, .prow.accent .pbox) { color: #000000;
    background: linear-gradient(135deg, var(--accent-from), var(--accent-to)); }
.slide.dark .photo-text { background: transparent !important; }

/* ---------- lange Überschriften: Bestandslayouts verkleinern, damit nichts abgeschnitten wird ---------- */
.text-col h2, .team-people h2, .three-columns h2, .chart-text-content h2 { font-size: 72px; line-height: 1.1; margin-bottom: 36px; }
.team-people h2 { margin-bottom: 40px; }
.three-columns { padding-bottom: 180px; }
.three-columns h2 { margin-bottom: 50px; }
.big-number { font-size: 150px; margin: 20px 0; }
.team-grid { padding-bottom: 170px; }
.person-name { font-size: 28px; }
.person-title { font-size: 22px; }
.long .title-content h1, .long.title-slide h1 { font-size: 80px; line-height: 1.12; }
.long.chapter .title-content h1, .long.closing .title-content h1, .long.poll .title-content h1 { font-size: 76px; }
.wide-photos .cta-button, .chart-text-content .cta-button { margin-top: 10px; }

/* ---------- full_photo: randabfallend, Text neben dem Badge ---------- */


/* ---------- Feinschliff (Runde 2) ---------- */
/* Buttons: größeres Label, Verlauf, mehr Abstand nach oben */
.cta-button { font-size: 34px; padding: 22px 56px; margin-top: 64px;
    background: linear-gradient(135deg, var(--accent-from), var(--accent-to)); color: #000000; }
.cta-button:hover { background: linear-gradient(135deg, var(--accent-to), var(--accent-from)); }
.chart-text-content .subtext { margin-bottom: 0; }
/* Hintergrundkreise zurückhaltender */
.presentation .slide::before { opacity: 0.32 !important; }
.presentation .slide.dark::before { opacity: 0.30 !important; }
/* Dark: Zahl weiß, Diagramm heller */
.slide.dark .big-number { color: #ffffff; }
.slide.dark .chart-image { filter: invert(1) hue-rotate(180deg) brightness(1.9) saturate(1.4); }
/* QR-Code: nicht in der Ecke, sondern neben der Illustration */
.title-slide .title-illu-container { gap: 50px; align-items: center; }
.title-slide .qr-code-wrapper.qr-badge { position: relative; bottom: auto; right: auto; flex-shrink: 0; margin-right: 140px; width: 280px; height: 280px; }
.title-slide.has-illu .title-illu { min-width: 0; flex: 1; }
.title-slide.has-qr { grid-template-columns: 1fr 1.15fr; }
.title-slide .qr-code-wrapper.qr-badge { width: 240px; height: 240px; }
.qr-code-wrapper.qr-badge { right: 140px; bottom: 190px; }
/* full_photo: volles Foto, Text auf Box */
.slide.full-photo { padding: 0; }
.slide.full-photo .photos-full { position: absolute !important; inset: 0; z-index: 0; }
.slide.full-photo .badge-label, .slide.full-photo .slide-number { color: #ffffff; text-shadow: 0 2px 12px rgba(0,0,0,0.55); }
.photo-box { position: absolute !important; width: max-content; max-width: 1050px; padding: 40px 56px; z-index: 2;
    background: rgba(255,255,255,0.9); color: #000000; }
.slide.dark .photo-box { background: rgba(0,0,0,0.6); color: #ffffff; }
.photo-box h2 { font-size: 60px; font-weight: 800; line-height: 1.1; margin-bottom: 12px; }
.photo-box .intro { font-size: 36px; margin-bottom: 0; }
/* Fotofolgen: nichts ragt in den Footer */
.slide.photo-grid, .slide.photo-top { padding-bottom: 190px; }
.slide.photo-grid .photos-grid { min-height: 0; }
.slide.photo-top .photos-top { min-height: 0; }

/* ---------- Kapitel, Schluss, Umfrage (Titel-Variante) ---------- */
.chapter .title-content h1, .closing .title-content h1 { font-size: 96px; font-weight: 900; }
.poll .title-content h1 { font-size: 120px; line-height: 1.1; }
.poll { grid-template-columns: 1fr; grid-template-rows: 1fr; }
.poll .title-illu-container:empty { display: none; }
.closing .subline { font-size: 40px; }

/* ---------- split / laptop / portrait: Text und Bild 50/50 ---------- */
.split, .laptop-slide, .portrait { display: grid; grid-template-columns: 1fr 1fr; gap: 80px; align-items: center; justify-content: normal; }
.split.flip .illu-box, .laptop-slide.flip .laptop { order: 1; }
.split.flip .split-text, .laptop-slide.flip .split-text { order: 2; }
.split .illu-box { height: 800px; }
.split-text h2 { margin-bottom: 36px; }

/* ---------- cards: 2 bis 3 Karten, senkrecht versetzt ---------- */
.cards-slide, .circles-slide, .numbers-slide, .steps-slide, .process-slide, .list-slide, .wall-slide { justify-content: flex-start; gap: 20px; padding-top: 90px; }
.numbers-slide, .circles-slide, .process-slide, .list-slide { justify-content: center; padding-top: 60px; padding-bottom: 160px; }
.cards-row { display: flex; gap: 50px; align-items: flex-start; margin-top: 30px; }
.card { flex: 1; padding: 44px; min-height: 480px; display: flex; flex-direction: column; gap: 22px; }
.card:nth-child(2) { margin-top: 90px; }
.card:nth-child(3) { margin-top: 30px; }
.card h3 { font-size: 44px; font-weight: 800; }

/* ---------- circles: vier versetzte Kreise ---------- */
.circ-row { display: flex; gap: 30px; align-items: flex-start; margin-top: 20px; }
.circ { width: 400px; height: 400px; border-radius: 50%; padding: 60px; display: flex; flex-direction: column;
        align-items: center; justify-content: center; text-align: center; gap: 12px; }
.circ:nth-child(even) { margin-top: 120px; }
.circ h3 { font-size: 34px; font-weight: 800; }
.circ p { font-size: 22px; line-height: 1.25; }
.circ .badge-disc, .circ .card-badge { width: 90px; height: 90px; }
.slide.dark .circ .badge-disc { width: 100px; height: 100px; }

/* ---------- numbers ---------- */
.num-row { display: flex; gap: 50px; margin-top: 50px; }
.num { flex: 1; padding: 44px; }
.num-big { font-size: 150px; font-weight: 900; line-height: 1; }
.num-big .nv { color: #02a98a; }
.slide.dark .num-big .nv { color: var(--primary); }
.num-big .unit { margin-left: 6px; }
.num p { margin-top: 20px; font-size: 30px; }

/* ---------- statement ---------- */
.statement { align-items: center; justify-content: center; text-align: center; gap: 30px; padding-left: 200px; padding-right: 200px; }
.statement .illu-box { height: 260px; }
.statement h1 { font-size: 96px; font-weight: 900; margin-bottom: 0; }

/* ---------- steps: Treppe ---------- */
.steps-row { display: flex; gap: 20px; align-items: flex-end; flex: 1; padding-bottom: 200px; }
.step { flex: 1; padding: 36px; display: flex; flex-direction: column; gap: 14px; }
.step-nr { font-size: 70px; font-weight: 900; line-height: 1; }
.step h3 { font-size: 36px; font-weight: 800; }
.step p { font-size: 24px; }

/* ---------- process: vorher / nachher ---------- */
.prow { display: flex; align-items: center; gap: 40px; margin-top: 30px; }
.plabel { width: 260px; font-size: 40px; font-weight: 800; flex-shrink: 0; }
.pboxes { display: flex; align-items: center; gap: 16px; flex: 1; }
.pbox { flex: 1; padding: 34px 24px; font-size: 28px; font-weight: 600; text-align: center; }
.arrow { font-size: 40px; font-weight: 800; }

/* ---------- list: nummerierte Zeilen ---------- */
.lrows { display: flex; flex-direction: column; gap: 14px; margin-top: 20px; }
.lrow { display: flex; align-items: center; gap: 40px; padding: 22px 36px; }
.lnr { font-size: 64px; font-weight: 900; width: 110px; flex-shrink: 0; color: #02a98a; }
.slide.dark .lnr { color: var(--primary); }
.lrow h3 { font-size: 38px; font-weight: 800; }
.lrow p { font-size: 24px; }

/* ---------- laptop (einzige Form mit runden Ecken) ---------- */
.laptop { display: flex; flex-direction: column; align-items: center; }
.laptop-screen { width: 100%; background: #111111; padding: 16px; border-radius: 22px 22px 0 0; }
.laptop-shot { width: 100%; display: block; aspect-ratio: 16 / 10; object-fit: cover; border-radius: 6px; }
.laptop-base { width: 112%; height: 22px; background: #cfd4d2; border-radius: 0 0 26px 26px; }
.slide.dark .laptop-base { background: #5a7f78; }

/* ---------- portrait ---------- */
.portrait-col { display: flex; justify-content: center; }
.portrait-img { width: 620px; height: 620px; border-radius: 50%; object-fit: cover; }
.portrait .person-name { font-size: 36px; font-weight: 800; margin-top: 20px; margin-bottom: 4px; }
.portrait .person-title { font-size: 26px; }

/* ---------- wall ---------- */
.wall-slide { padding-bottom: 160px; }
.wall { display: grid; gap: 16px; flex: 1; margin-top: 20px; min-height: 0; grid-auto-rows: 1fr; }
.wall-2 { grid-template-columns: repeat(2, 1fr); } .wall-3 { grid-template-columns: repeat(3, 1fr); }
.wall-4 { grid-template-columns: repeat(4, 1fr); } .wall-5 { grid-template-columns: repeat(5, 1fr); }
.wall-tile { overflow: hidden; background: var(--card); min-height: 0; position: relative; }
.wall-img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; display: block; }

/* ---------- Runde 3 ---------- */
p.kicker { font-size: 44px; font-weight: 800; color: #02a98a; margin-bottom: 24px; line-height: 1.1; }
.slide.dark p.kicker { color: var(--primary); }
.title-slide.has-qr { grid-template-columns: 1fr 1.3fr; }
.illu-qr { position: relative; display: inline-block; margin-right: 120px; }
.title-slide.has-qr .title-illu { height: 720px; width: auto; max-width: none; max-height: none; flex: none; }
.illu-qr .qr-code-wrapper.qr-badge { position: absolute !important; right: 10px; bottom: 40px; margin: 0; width: 240px; height: 240px; }
.title-slide.flip .title-illu-container { order: -1; justify-content: flex-start; }
.title-slide.flip.has-illu { padding-right: 120px; padding-left: 0; }
.title-slide.flip .illu-qr { margin-right: 0; }
.slide.dark .chart-image.dark-native { filter: none; mix-blend-mode: normal; }

.team-grid { grid-template-columns: 1fr 2fr; gap: 90px; align-items: center; padding-bottom: 170px; }
.team-grid.flip { grid-template-columns: 2fr 1fr; }
.team-head h2 { font-size: 72px; margin-bottom: 30px; }
.team-head .team-illu { max-width: 220px; margin-top: 20px; }
.people-grid { grid-template-columns: repeat(var(--n, 4), 1fr); gap: 36px; }

.photo-box.bl { left: 120px; bottom: 170px; } .photo-box.br { right: 120px; bottom: 170px; }
.photo-box.tl { left: 120px; top: 90px; } .photo-box.tr { right: 120px; top: 90px; }

.split .illu-box { height: 760px; padding-bottom: 90px; }
.split-photo { height: 800px; overflow: hidden; }
.split-photo-img { width: 100%; height: 100%; object-fit: cover; display: block; }
.split.flip .split-photo { order: 1; }
.split.large .split-text h2 { font-size: 84px; font-weight: 900; line-height: 1.08; }
.split.large .intro { font-size: 44px; }

.steps-slide, .list-slide { display: grid; grid-template-columns: 2fr 1fr; gap: 80px; align-items: center;
    padding: 90px 120px 190px; justify-content: normal; }
.steps-slide.flip { grid-template-columns: 1fr 2fr; }
.steps-row { align-self: end; padding-bottom: 0; flex: none; }
.side-text h2 { margin-bottom: 30px; }
.list-slide { grid-template-columns: 1fr 1.5fr; }
.list-slide.flip { grid-template-columns: 1.5fr 1fr; }
.lrows { margin-top: 0; }
.lrow:nth-child(1) { background: #e3f2b4; } .lrow:nth-child(2) { background: #cdeab0; }
.lrow:nth-child(3) { background: #b4e6bf; } .lrow:nth-child(4) { background: #a0e0cc; }
.lrow:nth-child(5) { background: #8cdad2; } .lrow:nth-child(6) { background: #7cd2cf; }
.slide.dark .lrow:nth-child(1) { background: rgba(168,219,32,0.30); } .slide.dark .lrow:nth-child(2) { background: rgba(120,215,100,0.28); }
.slide.dark .lrow:nth-child(3) { background: rgba(60,210,130,0.28); } .slide.dark .lrow:nth-child(4) { background: rgba(2,206,155,0.28); }
.slide.dark .lrow:nth-child(5) { background: rgba(0,200,190,0.28); } .slide.dark .lrow:nth-child(6) { background: rgba(0,180,200,0.28); }

.portrait-col { flex-direction: column; align-items: center; }
.portrait-img { width: 560px; height: 560px; }
.portrait .person-name { margin-top: 28px; }
.portrait .person-title { margin-bottom: 0; }
.wall-slide { padding-bottom: 150px; }

/* ---------- Runde 4 ---------- */
.big-number { margin: 0 0 24px; }
.chart-text-content h2 { margin-bottom: 0; }
/* Team: größer und verteilt */
.team-grid .people-grid { display: grid; grid-template-columns: repeat(var(--cc, 2), 1fr); row-gap: 40px; column-gap: 20px; align-items: start; }
.team-grid .person { width: 300px; justify-self: center; }
.team-grid .person-photo { width: 300px; height: 300px; margin-bottom: 18px; }
.team-grid .person-name { font-size: 32px; }
.team-grid .person-title { font-size: 24px; }
.team-grid .person:nth-child(4n+1) { transform: translate(40px, -20px); }
.team-grid .person:nth-child(4n+2) { transform: translate(60px, 40px); }
.team-grid .person:nth-child(4n+3) { transform: translate(-70px, -10px); }
.team-grid .person:nth-child(4n+4) { transform: translate(-20px, 30px); }
/* Dark: Akzentflächen so abdunkeln, dass der Text weiß bleibt */
.slide.dark :is(.card.accent, .circ.accent, .step.accent, .prow.accent .pbox) { background: linear-gradient(135deg, #2f8f2f, #067a68); color: #ffffff; }
.slide.dark .card.accent p, .slide.dark .circ.accent p { color: #ffffff; }
/* Zahlen: ganze Zahl farbig, abwechselnd */
.num-big .nv, .slide.dark .num-big .nv { color: inherit; }
.num:nth-child(1) .num-big { color: #00a99d; } .num:nth-child(2) .num-big { color: #6f9f0a; }
.num:nth-child(3) .num-big { color: #1b8f55; } .num:nth-child(4) .num-big { color: #00b389; }
.slide.dark .num:nth-child(1) .num-big { color: #02ce9b; } .slide.dark .num:nth-child(2) .num-big { color: #a8db20; }
.slide.dark .num:nth-child(3) .num-big { color: #5fe0b0; } .slide.dark .num:nth-child(4) .num-big { color: #7ae8c0; }
/* Steps nicht bis an den Rand */
.steps-slide { padding-bottom: 270px; }
/* Laptop: mehr Luft zum Text */
.laptop-slide { gap: 160px; }
.laptop-base { width: 104%; }
/* Wall: 12er-Raster, damit die letzte Reihe zentriert werden kann; mehr Abstand zum Footer */
.wall-slide { padding-bottom: 200px; }
.wall { grid-template-columns: repeat(var(--c, 8), 1fr); }
.wall .wall-tile { grid-column: span 2; }

/* ---------- Runde 5 ---------- */
.steps-row { align-self: center; height: 560px; width: 100%; max-height: 560px; align-items: flex-end; overflow: hidden; }
.steps-row .step { min-height: 0; }
.photos-collage .photo { position: relative; }
.photos-collage .photo:nth-child(odd) { top: -50px; }
.photos-collage .photo:nth-child(even) { top: 60px; }
.chart-text-content .cta-button { margin-top: 100px; }
'''

# ============================================================================
# MAIN
# ============================================================================

def _mode_of(slide: Dict[str, Any], default: str) -> str:
    m = str(slide.get('mode', default) or 'light').lower()
    return 'dark' if m == 'dark' else 'light'

def build_presentation(markdown_path: str, output_path: str = 'index.html'):
    pres = MarkdownPresentation(markdown_path)

    global DEFAULT_BADGE
    DEFAULT_BADGE = str(pres.metadata.get('badge') or pres.metadata.get('title') or 'one.design')
    default_mode = str(pres.metadata.get('mode', 'light'))

    slides_html = []
    for slide_data in pres.slides:
        renderer = get_renderer(slide_data.get('layout', 'title'))
        slide_data['_dark'] = _mode_of(slide_data, default_mode) == 'dark'
        html = renderer.render(slide_data)
        if slide_data['_dark']:
            html = html.replace('<section class="slide ', '<section class="slide dark ', 1)
        if slide_data.get('circle') in (False, 'off', 'none'):
            html = html.replace('<section class="slide ', '<section class="slide no-circle ', 1)
        slides_html.append(html)

    total = len(slides_html)
    slides_html = [
        h.rstrip()[:-len('</section>')] + f'<div class="slide-number">{i} / {total}</div></section>'
        if h.rstrip().endswith('</section>') else h
        for i, h in enumerate(slides_html, 1)
    ]

    # Badge-Symbol: Titelbild der ersten Folie klein statt des grünen Kreises (badge_icon: false schaltet ab)
    badge_icon = pres.metadata.get('badge_icon', None)
    if badge_icon is None and pres.slides:
        badge_icon = pres.slides[0].get('illustration', '')
    badge_css = ''
    if badge_icon and (HERE / "assets" / str(badge_icon)).is_file():
        src = asset_src("badge", str(badge_icon))
        badge_css = ("<style>.badge-label::before{background:url('" + src + "') center/contain no-repeat;"
                     "border-radius:0;mix-blend-mode:multiply;}"
                     ".slide.dark .badge-label::before{border-radius:50%;"
                     "background:url('" + src + "') center/78% no-repeat, linear-gradient(135deg,#93c01c,#02ce9b);"
                     "background-blend-mode:multiply,normal;mix-blend-mode:normal;}</style>")

    typo = BRAND['typography']['sizes']
    html = HTML_TEMPLATE.format(
        title=pres.metadata.get('title', 'Presentation'),
        primary_color=BRAND['colors']['primary'],
        secondary_color=BRAND['colors']['secondary'],
        font_family=BRAND['typography']['font_family'],
        h1_size=f"{typo['h1']['size_px']}px", h1_weight=typo['h1']['weight'],
        h2_size=f"{typo['h2']['size_px']}px", h2_weight=typo['h2']['weight'],
        intro_size=f"{typo['intro']['size_px']}px", body_size=f"{typo['body']['size_px']}px",
        bullet_size=f"{typo['body']['size_px']}px",
        padding=f"{BRAND['layout']['padding']['vertical']} {BRAND['layout']['padding']['horizontal']}",
        slides_html='\n'.join(slides_html),
    )

    # Farben des Dark Mode aus BRAND.json (Rückfall: Werte aus der CSS)
    modes = BRAND.get('modes', {}).get('dark', {})
    extra = EXTRA_CSS
    for key, var in (('background_from', '--dark-from'), ('background_to', '--dark-to'),
                     ('accent_from', '--accent-from'), ('accent_to', '--accent-to')):
        if modes.get(key):
            extra = re.sub(re.escape(var) + r':\s*#[0-9a-fA-F]{6}', f"{var}: {modes[key]}", extra, count=1)

    # Weitere Werte aus BRAND.json (palette, circles) in die CSS einsetzen
    pal = BRAND.get('palette', {})
    swap = {'#02a98a': pal.get('text_akzent_hell'), '#2f8f2f': pal.get('akzent_dunkel_von'),
            '#067a68': pal.get('akzent_dunkel_bis')}
    for old, new in zip(['#00a99d', '#6f9f0a', '#1b8f55', '#00b389'], pal.get('zahlen_hell', [])):
        swap[old] = new
    for old, new in zip(['#02ce9b', '#a8db20', '#5fe0b0', '#7ae8c0'], pal.get('zahlen_dunkel', [])):
        pass  # Dunkel-Zahlen stimmen mit Akzentfarben überein; nur über BRAND ändern, wenn abweichend
    for old, new in swap.items():
        if new and old != new:
            extra = extra.replace(old, new)
    circ = BRAND.get('circles', {})
    if circ.get('opacity_light') is not None:
        extra = extra.replace('.presentation .slide::before{ opacity: 0.32 !important; }', '')
        extra = re.sub(r'(\.presentation \.slide::before \{ opacity: )[\d.]+', lambda m: m.group(1) + str(circ['opacity_light']), extra)
        extra = re.sub(r'(\.presentation \.slide\.dark::before \{ opacity: )[\d.]+', lambda m: m.group(1) + str(circ['opacity_dark']), extra)
    if modes.get('surface'):
        extra = re.sub(r'--card-dark:\s*rgba\([^)]*\)', f"--card-dark: {modes['surface']}", extra, count=1)
    extra += "\n.slide.no-circle::before { display: none; }\n"
    html = html.replace('</style>', extra + '</style>', 1)
    if badge_css:
        html = html.replace('</head>', badge_css + '</head>', 1)

    # Schrift Fira Sans direkt einbetten (Rückfall: Google-Fonts-Link)
    font_dir = HERE / "fonts"
    font_faces = []
    for weight in (400, 600, 700, 800, 900):
        ff = font_dir / f"fira-sans-latin-{weight}-normal.woff2"
        if ff.is_file():
            font_faces.append(
                "@font-face{font-family:'Fira Sans';font-style:normal;font-weight:%d;font-display:swap;"
                "src:url(data:font/woff2;base64,%s) format('woff2');}"
                % (weight, base64.b64encode(ff.read_bytes()).decode("ascii")))
    if len(font_faces) == 5:
        html = re.sub(r'\s*<link[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>', '', html)
        html = html.replace('</head>', '<style>' + ''.join(font_faces) + '</style></head>', 1)

    # Skalierung: alle px/rem im CSS an die Foliengröße koppeln (Basis 1920x1080)
    def _scale_css(m):
        css = m.group(0)
        css = re.sub(r'(-?\d*\.?\d+)rem', lambda x: f"calc({float(x.group(1))*16:g} * var(--u))", css)
        css = re.sub(r'(?<![\w#-])(-?\d*\.?\d+)px',
                     lambda x: f"calc({x.group(1)} * var(--u))" if x.group(1) not in ('0',) else '0', css)
        return css
    html = re.sub(r'<style>.*?</style>', _scale_css, html, flags=re.S)

    Path(output_path).write_text(html, encoding='utf-8')
    print(f"✅ Presentation built: {output_path}")
    print(f"   {len(pres.slides)} slides")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python build.py <input.md> [output.html]")
        sys.exit(1)
    build_presentation(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'index.html')
