#!/usr/bin/env python3
"""Save pages of a website as a source, and write short text files to read in their place.

    python _system/capture.py ADDRESS [ADDRESS ...] --to 1_sources/YYYY-MM-DD_website

Standard library only. It sends plain GET requests to the host of each address and to no other host.
It saves each page, its style files and its images as the server sent them. It runs no script, sends no
form and follows no link. It never writes over a file that exists.

For each page it writes two text files:
  NAME.txt        the address, the page data, the visible text in order, and the links
  NAME-look.txt   the fonts, the colours with their use, the form of headings, buttons, boxes and images
"""
import html
import re
import struct
import sys
import urllib.error
import urllib.request
import zlib
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 8_000_000
MAX_IMAGES = 40
LITTLE_TEXT = 60
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
SILENT = {"script", "style", "svg", "noscript", "template"}
INLINE = {"a", "abbr", "b", "cite", "code", "em", "i", "mark", "q", "s", "small", "span", "strong", "sub", "sup",
          "time", "u", "br", "wbr"}
HEADS = {"h1": "# ", "h2": "## ", "h3": "### ", "h4": "#### ", "h5": "##### ", "h6": "###### ", "li": "- "}
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".ico", ".avif"}
COLOUR = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b"
                    r"|(?:rgb|hsl)a?\((?:[^()]|\([^()]*\))*\)|oklch\([^()]*\)")
SHOWN = ("font-family", "font-size", "font-weight", "line-height", "letter-spacing", "text-transform",
         "color", "background", "background-color", "background-image", "border", "border-width", "border-color",
         "border-radius", "box-shadow", "padding", "padding-left", "padding-right", "padding-top", "padding-bottom",
         "padding-inline", "padding-block", "filter", "backdrop-filter")
BOX = ("background", "background-color", "background-image", "border", "border-width", "box-shadow")


def bare(host):
    return host.lower().removeprefix("www.")


def same_host(a, b):
    a, b = urlsplit(a), urlsplit(b)
    return a.scheme in ("http", "https") and bare(a.netloc) == bare(b.netloc)


class SameHost(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not same_host(newurl, req.full_url):
            raise urllib.error.URLError(f"it leads to another host: {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


OPENER = urllib.request.build_opener(SameHost)


def fetch(address):
    req = urllib.request.Request(address, headers={"User-Agent": "Mozilla/5.0 (compatible; page-capture)"})
    with OPENER.open(req, timeout=30) as answer:
        data = answer.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("larger than 8 MB")
        return data, answer.headers.get_content_type(), answer.headers.get_content_charset() or (
            m.group(1).decode() if (m := re.search(rb"charset=[\"']?([\w-]+)", data[:2048])) else "utf-8")


def safe_name(address, default):
    name = unquote(urlsplit(address).path.rstrip("/").split("/")[-1])
    return re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip(".-") or default


class Page(HTMLParser):
    """The visible text as lines, and every element with its classes and its own style."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines, self.now, self.prefix = [], "", ""
        self.silent, self.in_title, self.title = 0, False, ""
        self.meta, self.links, self.images, self.styles, self.icons = [], [], [], [], []
        self.elements, self.css, self.data = [], [], []
        self.raw = None
        self.link = None
        self.after_link = False

    def flush(self):
        text = re.sub(r"\s+", " ", self.now).strip()
        if text:
            self.lines.append(self.prefix + text)
        self.now, self.prefix = "", ""

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag in SILENT:
            self.silent += 1
            if tag == "style":
                self.raw = self.css
            elif tag == "script" and "ld+json" in a.get("type", ""):
                self.raw = self.data
            return
        if self.silent:
            return
        self.elements.append((tag, a.get("class", "").split(), a.get("style", "")))
        if tag == "title":
            self.in_title = True
        elif tag == "meta":
            key = a.get("name") or a.get("property")
            if key and a.get("content") and re.match(r"(description|keywords|theme-color|author|og:|twitter:)", key):
                self.meta.append(f"{key}: {a['content']}")
        elif tag == "link":
            rel = a.get("rel", "").lower()
            if "stylesheet" in rel:
                self.styles.append(a.get("href", ""))
            elif "icon" in rel:
                self.icons.append(a.get("href", ""))
        elif tag == "img":
            self.flush()
            if a.get("alt"):
                self.lines.append(f"[image: {a['alt']}]")
            self.images.append((a.get("src", ""), a.get("alt", "")))
        elif tag == "video" and a.get("poster"):
            self.images.append((a["poster"], "poster of a film"))
        elif tag == "a":
            self.now += " " if self.after_link else ""  # two links side by side are two words
            self.link = [a.get("href", ""), "", a.get("aria-label") or a.get("title") or ""]
        if tag == "br":
            self.now += " "
        elif tag not in INLINE:
            self.flush()
            self.prefix = HEADS.get(tag, "")

    def handle_startendtag(self, tag, attrs):
        if tag not in SILENT:
            self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag in SILENT:
            self.silent = max(0, self.silent - 1)
            self.raw = None
            return
        if self.silent or tag in VOID:
            return
        if tag == "title":
            self.in_title = False
        elif tag == "a" and self.link:
            text = re.sub(r"\s+", " ", self.link[1]).strip() or self.link[2]
            self.links.append((text[:80], self.link[0]))
            self.link, self.after_link = None, True
        if tag not in INLINE:
            self.flush()

    def handle_data(self, data):
        if self.raw is not None:
            self.raw.append(data)
        elif self.in_title:
            self.title += data
        elif not self.silent:
            self.now += data
            self.after_link = False
            if self.link:
                self.link[1] += data + " "


def as_hex(value):
    """The six-digit form of a colour, or None for one that cannot be seen."""
    m = re.match(r"rgba?\(\s*(\d{1,3})[\s,]+(\d{1,3})[\s,]+(\d{1,3})\s*(?:[,/]\s*([^)]*))?", value)
    if m:
        if re.fullmatch(r"0(\.0+)?%?", (m.group(4) or "").strip()):
            return None
        return "#%02x%02x%02x" % tuple(min(255, int(x)) for x in m.groups()[:3])
    if value.startswith("#"):
        value = value.lower()
        if len(value) in (4, 5):
            value = "#" + "".join(c * 2 for c in value[1:])
        return None if len(value) == 9 and value.endswith("00") else value[:7]
    return None if "var(" in value else value


def opacity(value):
    """How much of a colour shows, as " at 3%", or nothing for a full colour."""
    part = None
    m = re.match(r"(?:rgb|hsl)a?\((?:[^,()]+,){3}\s*([\d.]+%?)\s*\)|(?:rgb|hsl)a?\([^/]*/\s*([\d.]+%?)\s*\)", value)
    if m:
        text = m.group(1) or m.group(2)
        part = float(text.rstrip("%")) / (100 if text.endswith("%") else 1)
    elif re.fullmatch(r"#[0-9a-fA-F]{8}", value):
        part = round(int(value[7:], 16) / 255, 2)
    elif re.fullmatch(r"#[0-9a-fA-F]{4}", value):
        part = round(int(value[4] * 2, 16) / 255, 2)
    return f" at {part * 100:.3g}%" if part is not None and part < 0.995 else ""


def css_rules(text):
    """Each rule as (condition, selector, body). The condition is the @media line around it, or nothing."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    stack, start = [], 0
    for m in re.finditer(r"[{}]", text):
        piece = text[start:m.start()]
        if m.group() == "{":
            stack.append(piece.split(";")[-1].strip())
        elif stack:
            head = stack.pop()
            if not re.match(r"@(?!font-face)", head) and not any("keyframes" in s for s in stack):
                yield " ".join(s for s in stack if s.startswith("@media")), head, piece
        start = m.end()


def declarations(text):
    for part in text.split(";"):
        if ":" in part:
            key, value = part.split(":", 1)
            yield key.strip().lower(), re.sub(r"\s+", " ", value).strip()


def look(page, css):
    """What the page uses of its style files, in a few lines."""
    use, tags = Counter(), defaultdict(Counter)
    for tag, classes, _ in page.elements:
        use[tag] += 1
        for c in set(classes):
            use["." + c] += 1
            tags["." + c][tag] += 1
    rules, faces, named = defaultdict(list), defaultdict(set), {}
    for media, selector, body in css_rules(css):
        pairs = list(declarations(body))
        if selector.startswith("@font-face"):
            d = dict(pairs)
            faces[d.get("font-family", "").strip("'\"")].add(d.get("font-weight", "400"))
            continue
        for key, value in pairs:
            if key.startswith("--") and not key.startswith("--tw") and len(value) < 90 and (
                    COLOUR.search(value) or "font" in key):
                named.setdefault(key, value)
        for one in re.split(r",(?![^(]*\))", selector):
            one = re.sub(r"\\(.)", r"\1", one.strip())
            if one in use:
                rules[one].append((media, pairs))

    def real(value):
        """A value with the named values put in."""
        for _ in range(3):
            value = re.sub(r"var\((--[\w-]+)(?:,([^()]*))?\)", lambda m: named.get(m.group(1), m.group(2) or m.group(0)), value)
        return value

    fonts, colours, places = Counter(), Counter(), defaultdict(Counter)

    def take(key, value, count, where):
        if key.startswith("--tw") and not key.startswith("--tw-gradient"):
            return
        value = real(value)
        if key == "font-family" and value != "inherit":
            fonts[value[:90]] += count
        part = "gradient" if "gradient" in key + value else key
        for colour, seen in {(as_hex(c), opacity(c)) for c in COLOUR.findall(value)}:
            if colour:
                colours[colour] += count
                places[colour][f"{part}{seen} on {where}"] += count

    for one, found in rules.items():
        where = tags[one].most_common(1)[0][0] if one.startswith(".") else one
        for _, pairs in found:
            for key, value in pairs:
                take(key, value, use[one], where)
    for tag, _, style in page.elements:
        for key, value in declarations(style):
            take(key, value, 1, tag)

    def shown(tag, classes, style, more=()):
        """The text and box values of one form of an element, in the order in which they apply."""
        base, wide, mix = {}, defaultdict(dict), []
        for one in [tag] + ["." + c for c in classes]:
            for media, pairs in rules.get(one, []):
                width = re.search(r"min-width:\s*([\d.]+\w+)", media)
                if media and not width:
                    continue
                if not media:
                    mix += [as_hex(c) + opacity(c) for k, v in pairs if k.startswith("--tw-gradient")
                            for c in COLOUR.findall(real(v)) if as_hex(c)]
                into = wide[width.group(1)] if width else base
                into.update({k: real(v) for k, v in pairs if k in SHOWN + more})
        base.update({k: real(v) for k, v in declarations(style) if k in SHOWN + more})
        def tidy(d):
            out = []
            for k, v in d.items():
                v = COLOUR.sub(lambda m: (as_hex(m.group(0)) or "no-colour") + opacity(m.group(0)), v)
                v = re.sub(r"(?:0 )+no-colour(?: at 0%)?,?\s*", "", v)
                if "no-colour" in v:
                    continue
                if mix and "gradient" in v:
                    v = re.sub(r"var\(--tw-gradient-stops\)", ", ".join(dict.fromkeys(mix)), v)
                v = re.sub(r",?\s*var\(--tw-[^()]*\)|\s+!important", "", v).strip(", ")
                if v and v not in ("inherit", "transparent", "0", "0px", "none") and not (k == "font-size" and v == "100%"):
                    out.append(f"{k}: {v[:150]}")
            return "; ".join(out)
        return " | ".join([tidy(base) or "no own value"] + [f"from {w}: {tidy(d)}" for w, d in wide.items() if d])

    out = ["## Fonts, with the number of elements that name them", ""]
    out += [f"- {v} | {n}" for v, n in fonts.most_common(8)] or ["- none named"]
    out += [f"- loaded: {name}, weights {', '.join(sorted(w))}" for name, w in sorted(faces.items()) if name]
    out += ["", "## Colours, with the number of elements and the main places", ""]
    for value, n in colours.most_common(30):
        out.append(f"- {value} | {n} | {', '.join(p for p, _ in places[value].most_common(3))}")
    if named:
        out += ["", "## Named values in the style files", ""] + [f"- {k}: {v}" for k, v in list(named.items())[:40]]
    out += ["", "## Headings, text and buttons: each common form, with its number and its values", ""]
    for tag in ("body", "h1", "h2", "h3", "h4", "p", "button", "a"):
        forms = Counter()
        for t, c, s in page.elements:
            if t == tag:
                forms[shown(t, c, s)] += 1
        for values, n in forms.most_common(1 if tag in ("body", "h1") else 3):
            out.append(f"- {tag} | {n} of {use[tag]} | {values}")
    boxes = Counter()
    for t, c, s in page.elements:
        if t in ("a", "button", "div", "article", "section", "aside", "li", "figure", "header", "footer", "form", "input", "textarea"):
            values = shown(t, c, s)
            if "border-radius" in values and (t not in ("a", "button") or "padding" in values) and any(f"{k}:" in values for k in BOX):
                boxes[f"{t} | {{}} | {values}"] += 1
    if boxes:
        out += ["", "## Boxes and buttons with round corners: the common forms", ""]
        out += [f"- {line.replace('{}', f'{n} times', 1)}" for line, n in boxes.most_common(12)]
    words = Counter(shown(t, c, s, ("font-style", "background-clip", "-webkit-background-clip")) for t, c, s in page.elements)
    clipped = [(v, n) for v, n in words.items() if "background-clip: text" in v]
    if clipped:
        out += ["", "## Text filled with a colour mix", ""] + [f"- {n} times | {v}" for v, n in clipped[:4]]
    pictures = Counter(shown(t, c, s, ("width", "height", "object-fit")) for t, c, s in page.elements if t == "img")
    if pictures:
        out += ["", "## How the page shows its images: the common forms", ""]
        out += [f"- {n} of {use['img']} | {values}" for values, n in pictures.most_common(6)]
    return out


def picture_size(data):
    try:
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", data[16:24])
        if data[:3] == b"GIF":
            return struct.unpack("<HH", data[6:10])
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            if data[12:16] == b"VP8X":
                return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
            if data[12:16] == b"VP8L":
                bits = int.from_bytes(data[21:25], "little")
                return 1 + (bits & 0x3FFF), 1 + ((bits >> 14) & 0x3FFF)
            return tuple(v & 0x3FFF for v in struct.unpack("<HH", data[26:30]))
        if data[:2] == b"\xff\xd8":
            at = 2
            while at + 9 < len(data):
                size = struct.unpack(">H", data[at + 2:at + 4])[0]
                if 0xC0 <= data[at + 1] <= 0xCF and data[at + 1] not in (0xC4, 0xC8, 0xCC):
                    height, width = struct.unpack(">HH", data[at + 5:at + 9])
                    return width, height
                at += 2 + size
    except (struct.error, IndexError):
        pass
    return None


def png_colours(data):
    """The main colours of a small 8-bit PNG, such as a logo. None for any other picture."""
    size = picture_size(data)
    if data[:4] != b"\x89PNG" or not size or size[0] * size[1] > 1_500_000:
        return None
    depth, kind, interlace = data[24], data[25], data[28]
    step = {2: 3, 6: 4}.get(kind)
    if depth != 8 or interlace or not step:
        return None
    at, packed = 8, b""
    while at + 8 <= len(data):
        n = struct.unpack(">I", data[at:at + 4])[0]
        if data[at + 4:at + 8] == b"IDAT":
            packed += data[at + 8:at + 8 + n]
        at += 12 + n
    width, height = size
    row_len = width * step
    raw = zlib.decompressobj().decompress(packed, (row_len + 1) * height)
    if len(raw) < (row_len + 1) * height:
        return None
    before, count, clear = bytearray(row_len), Counter(), 0
    for y in range(height):
        start = y * (row_len + 1)
        how, row = raw[start], bytearray(raw[start + 1:start + 1 + row_len])
        for i in range(row_len if how else 0):
            left = row[i - step] if i >= step else 0
            up = before[i]
            if how == 1:
                add = left
            elif how == 2:
                add = up
            elif how == 3:
                add = (left + up) // 2
            else:
                corner = before[i - step] if i >= step else 0
                p = left + up - corner
                near = min((abs(p - left), 0, left), (abs(p - up), 1, up), (abs(p - corner), 2, corner))
                add = near[2]
            row[i] = (row[i] + add) & 255
        for i in range(0, row_len, step):
            if step == 4 and row[i + 3] < 128:
                clear += 1
            else:
                count[bytes(row[i:i + 3])] += 1
        before = row
    full = sum(count.values()) or 1
    main = ", ".join(f"#{c.hex()} {100 * n // full}%" for c, n in count.most_common(3))
    return main + (f"; {100 * clear // (width * height)}% of the picture is transparent" if clear else "")


def save(folder, name, data):
    path = folder / name
    if path.exists():
        if path.read_bytes() == data:
            return False
        sys.exit(f"stop: {path.name} exists in {folder.name} and is different. A newer version is a new delivery: use a new folder.")
    path.write_bytes(data)
    return True


def capture(address, folder):
    data, kind, charset = fetch(address)
    if "html" not in kind:
        save(folder, safe_name(address, "file"), data)
        print(f"saved {safe_name(address, 'file')}: not a page ({kind})")
        return
    path = "-".join(p for p in unquote(urlsplit(address).path).split("/") if p)
    name = re.sub(r"\.(html?|php|aspx?)$", "", safe_name("/" + path, "home")) or "home"
    save(folder, name + ".html", data)
    page = Page()
    page.feed(data.decode(charset, errors="replace"))
    page.flush()

    css, missed = list(page.css), []
    for href in dict.fromkeys(page.styles):
        full = urljoin(address, href)
        if not same_host(full, address):
            missed.append(f"{full}: on another host")
            continue
        try:
            text, _, code = fetch(full)
            save(folder, safe_name(full, "style.css"), text)
            css.append(text.decode(code, errors="replace"))
        except (OSError, ValueError, LookupError) as error:
            missed.append(f"{full}: {error}")

    pictures, seen = [], set()
    for src, alt in page.images + [(i, "icon of the page") for i in page.icons]:
        full = urljoin(address, src)
        if not src or src.startswith("data:") or full in seen:
            continue
        seen.add(full)
        if not same_host(full, address):
            missed.append(f"{full}: on another host")
            continue
        if len(pictures) >= MAX_IMAGES:
            missed.append(f"{full}: more than {MAX_IMAGES} images")
            continue
        try:
            body, what, _ = fetch(full)
            file = safe_name(full, "image")
            if not what.startswith("image/") and Path(file).suffix.lower() not in IMAGE_TYPES or "html" in what:
                missed.append(f"{full}: not an image ({what})")
                continue
            save(folder, file, body)
            size = picture_size(body)
            line = f"- {file} | {f'{size[0]} x {size[1]} pixels' if size else 'size not read'} | {alt or 'no image text'}"
            if re.search(r"logo|icon|brand", file + alt, re.I):
                main = png_colours(body)
                line += f" | main colours in the file: {main}" if main else ""
            pictures.append(line)
        except (OSError, ValueError, LookupError) as error:
            missed.append(f"{full}: {error}")

    inside, outside = [], []
    for text, href in dict.fromkeys(page.links):
        full = urljoin(address, href)
        if not href or href.startswith(("#", "javascript:")) or full.split("#")[0].rstrip("/") == address.rstrip("/"):
            continue
        (inside if same_host(full, address) else outside).append(f"- {text or 'no text'}: {full}")
    for name_in_css in dict.fromkeys(re.findall(r"url\(\s*['\"]?([^'\")]+\.(?:png|jpe?g|webp|gif|svg|avif))", "\n".join(css), re.I)):
        missed.append(f"{name_in_css}: an image that a style file names")
    words = sum(len(line.split()) for line in page.lines)
    text = [address, "", "## Page data", "", f"title: {page.title.strip()}"] + page.meta
    text += [re.sub(r"\s+", " ", d).strip() for d in page.data if d.strip()]
    text += ["", "## Visible text", ""] + page.lines
    text += ["", "## Links to pages of this website", ""] + (inside or ["- none"])
    text += ["", "## Links to other places", ""] + (outside or ["- none"])
    save(folder, name + ".txt", ("\n".join(text) + "\n").encode("utf-8"))
    style = [address, "Read from the page and its style files by _system/capture.py. rgb values are given as hex.", ""]
    style += look(page, "\n".join(css)) + ["", "## Images", ""] + (pictures or ["- none"])
    style += ["", "## Not saved", ""] + ([f"- {m}" for m in missed] or ["- nothing"])
    save(folder, name + "-look.txt", ("\n".join(style) + "\n").encode("utf-8"))

    print(f"{address}: {words} words, {len(pictures)} images, {len(missed)} not saved. Read {name}.txt and {name}-look.txt")
    if words < LITTLE_TEXT:
        print("  little text: if the page shows more, a script builds it. Open it in a browser tool and save the text you see as a file.")
    for line in inside[:30]:
        print("  page not captured yet " + line)


def main():
    args, failed = sys.argv[1:], False
    if "--to" not in args or args.index("--to") + 1 >= len(args) or args.index("--to") == 0:
        sys.exit(__doc__)
    at = args.index("--to")
    folder = (ROOT / args[at + 1]).resolve()
    if (ROOT / "1_sources").resolve() not in folder.parents:
        sys.exit("stop: the folder after --to must be inside 1_sources/")
    folder.mkdir(parents=True, exist_ok=True)
    for address in args[:at] + args[at + 2:]:
        if "://" not in address:
            address = "https://" + address
        try:
            capture(address, folder)
        except (OSError, ValueError, LookupError) as error:
            print(f"not saved: {address}: {error}")
            failed = True
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
