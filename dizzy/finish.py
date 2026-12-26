"""What the model wrote by name -> what the phone shows: page fixes, emoji -> icons, named icons -> drawings, photo / chart / map tags -> placeholder, chart, map."""
import re
from . import icons, slots, symbols
def page_rule(h):
    """the model sometimes writes html,body,svg{height:844px}: every icon would become as tall as the phone"""
    return re.sub(r"(<style[^>]*>)(.*?)(</style>)", lambda m: m[1] + re.sub(r"\b(html\s*,\s*body)\s*,\s*svg(?=\s*[,{])", r"\1", m[2]) + m[3], h, flags=re.S)
def style_link(h):
    return re.sub(r'(<script[^>]*\bsrc="https://)cdn\.tailwind\.com(?=["/?])', r"\1cdn.tailwindcss.com", h)
def finish(h):
    h = style_link(page_rule(h))
    try: h = symbols.texts(h)
    except Exception: pass
    return slots.fill(icons.expand(h))
