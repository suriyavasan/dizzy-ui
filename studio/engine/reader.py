"""Reads a page the person gave a link to, or looks a subject up in Wikipedia. Only the link or the search words leave this Mac.
A link is opened from here, so it may only lead to the public internet: never to this Mac or to devices in the home network."""
import html.parser, http.client, ipaddress, json, re, socket, urllib.parse
import pics
MAX = 1_500_000


class Bad(Exception): pass


def public_ip(host, port):
    try: L = [x[4][0] for x in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)]
    except OSError: raise Bad("This address was not found.")
    if not L or any(not ipaddress.ip_address(i.split("%")[0]).is_global for i in L): raise Bad("Only pages on the public internet can be read.")
    return L[0]


def fetch(url, hops=5, most=MAX):
    """-> (final address, kind, bytes). The address that was checked is the one that is opened, also after each redirect."""
    for _ in range(hops):
        u = urllib.parse.urlsplit(url)
        if u.scheme not in ("http", "https") or not u.hostname or u.username: raise Bad("This is not a web address.")
        try: port = u.port or (443 if u.scheme == "https" else 80)
        except ValueError: raise Bad("This is not a web address.")
        ip = public_ip(u.hostname, port); path = urllib.parse.quote((u.path or "/") + ("?" + u.query if u.query else ""), safe="/?=&%:@,;+~!*'()$-._")
        try:
            s = socket.create_connection((ip, port), 10)
            if u.scheme == "https": s = pics.ssl_ctx().wrap_socket(s, server_hostname=u.hostname)
            c = http.client.HTTPConnection(u.hostname, port, timeout=12); c.sock = s
            c.request("GET", path, headers={**pics.UA, "Accept": "text/html,application/xhtml+xml,text/plain,image/*;q=.8", "Accept-Language": "en", "Accept-Encoding": "identity"}); r = c.getresponse()
            if r.status in (301, 302, 303, 307, 308) and r.getheader("Location"): url = urllib.parse.urljoin(url, r.getheader("Location")); c.close(); continue
            if r.status in (401, 403, 429): raise Bad("This page does not let the app read it.")
            if r.status >= 400: raise Bad(f"The page answered with an error ({r.status}).")
            b = r.read(most); kind = (r.getheader("Content-Type") or "").lower(); c.close(); return url, kind, b
        except (OSError, http.client.HTTPException): raise Bad("The page did not answer.")
    raise Bad("The link leads in circles.")


class Page(html.parser.HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "nav", "footer", "form", "template", "iframe", "head"}
    def __init__(self): super().__init__(convert_charrefs=True); self.meta = {}; self.title = ""; self.out = []; self.skip = []; self.tag = ""; self.css = ""
    def handle_starttag(self, t, a):
        a = {k: v or "" for k, v in a}
        if t == "meta":
            k = (a.get("property") or a.get("name") or "").lower()
            if k and a.get("content"): self.meta.setdefault(k, a["content"].strip())
        if "style" in a: self.css += a["style"] + ";"
        if t in self.SKIP: self.skip.append(t)
        elif not self.skip and t in ("h1", "h2", "h3", "p", "li", "td", "dt", "dd", "blockquote", "figcaption"): self.tag = t; self.out.append([t, ""])
        if t in ("title", "style"): self.tag = t
    def handle_endtag(self, t):
        if t in self.skip:
            while self.skip and self.skip.pop() != t: pass
        if t in ("title", "style"): self.tag = ""
    def handle_data(self, d):
        if self.tag == "title": self.title += d
        elif self.tag == "style": self.css += d
        elif not self.skip and self.out: self.out[-1][1] += d


flat = lambda s, n=400: re.sub(r"\s+", " ", str(s)).strip()[:n]
def colours(css, first=None):
    """The colours a page uses most, without the greys."""
    n = {}
    for h in re.findall(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", css[:400_000]):
        h = "#" + ("".join(c * 2 for c in h) if len(h) == 3 else h).lower(); v = [int(h[i:i + 2], 16) for i in (1, 3, 5)]
        if max(v) - min(v) > 40: n[h] = n.get(h, 0) + 1
    return list(dict.fromkeys(([first.lower()] if first and re.match(r"^#[0-9a-fA-F]{6}$", first) else []) + sorted(n, key=lambda h: -n[h])))[:5]


def words(raw, kind="", room=2000):
    """room: how much text is wanted. The message box needs a little, a new app the whole page with its paragraphs."""
    whole = room > 2000
    m = re.search(r"charset=([\w-]+)", kind) or re.search(rb"charset=[\"']?([\w-]+)", raw[:3000]); enc = (m[1].decode() if m and isinstance(m[1], bytes) else m[1] if m else "utf-8")
    try: t = raw.decode(enc, "replace")
    except LookupError: t = raw.decode("utf-8", "replace")
    if "html" not in kind and "<html" not in t[:2000].lower(): return {"title": "", "text": t.strip()[:room] if whole else flat(t, 2400), "colours": []}
    p = Page()
    try: p.feed(t)
    except Exception: pass
    L = []; seen = set()
    for g, x in p.out:
        x = flat(x, 6000 if whole else 400)
        if len(x) < (3 if g[0] == "h" else 34 if g == "li" else 12) or x.lower() in seen: continue
        seen.add(x.lower()); L.append(x + ("." if g[0] != "h" and x[-1] not in ".!?:" else ":" if g[0] == "h" and x[-1] not in ".!?:" else ""))
    say = flat(p.meta.get("description") or p.meta.get("og:description") or "", 300); body = ""
    for x in L:
        if len(body) + len(x) > room: break
        body += ("\n\n" if whole and x[-1] == ":" else "") + x + ("\n" if whole else " ")
    return {"title": flat(p.meta.get("og:title") or p.title, 90), "text": (say + " " if say and say.lower()[:60] not in body.lower() else "") + body.strip(), "colours": colours(p.css, p.meta.get("theme-color")), "image": p.meta.get("og:image", "")}


def read(url, room=2000, files=False):
    """-> {url, host, title, text, colours}, or {url, raw} when the link is a picture, and with files=True also a PDF or a Word file."""
    url = url if re.match(r"^https?://", url, re.I) else "https://" + url
    end, kind, raw = fetch(url[:2000], most=25_000_000 if files else MAX); host = re.sub(r"^www\.", "", urllib.parse.urlsplit(end).hostname or "")
    if kind.startswith("image/") and "svg" not in kind: return {"url": end, "host": host, "title": host, "raw": raw}
    if files and (raw[:5] == b"%PDF-" or re.search(r"pdf|msword|wordprocessingml|opendocument\.text|rtf", kind)):
        n = urllib.parse.unquote(urllib.parse.urlsplit(end).path.rsplit("/", 1)[-1]) or host; more = next((x for k, x in (("pdf", ".pdf"), ("wordprocessingml", ".docx"), ("msword", ".doc"), ("opendocument", ".odt"), ("rtf", ".rtf")) if k in kind), "")
        return {"url": end, "host": host, "title": n, "raw": raw, "file": n if "." in n else n + more}
    if not re.search(r"text/|html|json|xml", kind or "text/html"): raise Bad("This link is a file, not a page. Download it and add it here.")
    d = words(raw, kind, room); d.update(url=end, host=host); d["title"] = d["title"] or host
    if len(d["text"]) < 40: d["note"] = "This page shows almost no text without a browser or a sign-in, so only its name is used."
    return d


def look(q):
    """What Wikipedia knows about it: real names and numbers for the design."""
    q = flat(re.sub(r"[^\w\s'&.-]", " ", q), 80)
    if not q: return []
    try: d = json.loads(pics.get("https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", format="json", generator="search", gsrsearch=q, gsrlimit=4, prop="extracts|info", exintro=1, explaintext=1, exlimit=4, inprop="url")), wait=.4))
    except (OSError, ValueError) as e: raise Bad(str(e) if isinstance(e, OSError) else "The search did not answer.")
    return [{"title": p["title"], "text": flat(p.get("extract", ""), 900), "url": p.get("fullurl", ""), "host": "wikipedia.org"} for p in sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p["index"]) if p.get("extract")]
