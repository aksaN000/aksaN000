"""Appends a content hash to every assets/*.svg link in README.md so GitHub's image cache never serves a stale plate."""
import hashlib
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"


def stamp(match):
    attr, path = match.group(1), match.group(2)
    digest = hashlib.sha1((ROOT / path).read_bytes()).hexdigest()[:8]
    return f'{attr}="{path}?v={digest}"'


# plates whose README alt text must always match the words drawn in them
SYNCED_ALT = ("preface", "present", "instruments")


def sync_alt(match):
    tag, name = match.group(0), match.group(1)
    title = re.search(r"<title>(.*?)</title>", (ROOT / "assets" / f"{name}.svg").read_text(encoding="utf-8"), re.S).group(1)
    return re.sub(r'alt="[^"]*"', lambda _: f'alt="{html.unescape(title).replace("&", "&amp;").replace(chr(34), "&quot;")}"', tag)


text = README.read_text(encoding="utf-8")
text = re.sub(r'<img src="assets/(' + "|".join(SYNCED_ALT) + r')\.svg[^>]*>', sync_alt, text)
updated = re.sub(r'(src|srcset)="(assets/[^"?]+\.svg)(?:\?v=[0-9a-f]+)?"', stamp, text)
README.write_text(updated, encoding="utf-8", newline="\n")
print(f"stamped {len(re.findall(r'src(?:set)?=\"assets/', updated))} images")
