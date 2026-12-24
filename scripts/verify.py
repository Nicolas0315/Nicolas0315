"""Validate profile assets without contacting external services."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

root = Path(__file__).resolve().parents[1]


class Images(HTMLParser):
    count = 0

    def handle_starttag(self, tag, attrs):
        if tag not in ("img", "source"):
            return
        values = dict(attrs)
        src = values.get("src" if tag == "img" else "srcset")
        if not src:
            raise ValueError(f"Empty image source at {self.getpos()}")
        url = urlsplit(src)
        if url.scheme or url.netloc:
            if url.scheme != "https" or not url.hostname:
                raise ValueError("Expected HTTPS image")
        else:
            path = (root / unquote(url.path)).resolve()
            if not path.is_relative_to(root) or not path.is_file():
                raise ValueError(f"Missing local asset at {self.getpos()}")
        self.count += 1


images = Images()
images.feed((root / "README.md").read_text(encoding="utf-8"))
images.close()
if not images.count:
    raise ValueError("No profile images found")
for svg in [*root.glob("*.svg"), *(root / "icons").glob("*.svg")]:
    if ElementTree.parse(svg).getroot().tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError(f"Invalid SVG root in {svg.name}")
print(f"Verified {images.count} image references and parsed local SVGs")
