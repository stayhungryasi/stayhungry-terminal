#!/usr/bin/env python3
"""Rebuild the hub from _source/page.html and copy the result into the repo (never the bot-owned feeds: build.py skips them).
usage: python3 -B hub_build.py [--pin <short commit hash>]   --pin replaces "h":"HEAD" of the newest changelog entry first"""
import os, shutil, subprocess, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
SRC = os.path.join(ROOT, "_source")


def template(s):
    """page.html with the `const L={...};` dictionary replaced by a marker (template.html)."""
    i = s.index("const L={"); n = i + len("const L="); depth, quote = 0, None
    while True:
        c = s[n]
        if quote:
            if c == "\\": n += 1
            elif c == quote: quote = None
        elif c in "'\"`": quote = c
        elif c == "{": depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0: break
        n += 1
    return s[:i] + "/*__DICT__*/" + s[n + 1 + (s[n + 1] == ";"):]


def main():
    page = os.path.join(SRC, "page.html")
    s = open(page, encoding="utf-8").read()
    if "--pin" in sys.argv:
        if s.count('"h":"HEAD"') != 1: sys.exit('expected exactly one "h":"HEAD" in the changelog')
        s = s.replace('"h":"HEAD"', f'"h":"{sys.argv[sys.argv.index("--pin") + 1]}"')
        open(page, "w", encoding="utf-8").write(s)
    open(os.path.join(SRC, "template.html"), "w", encoding="utf-8").write(template(s))
    out = os.path.join(tempfile.mkdtemp(), "hub")
    subprocess.run([sys.executable, "-B", os.path.join(SRC, "build.py"), page, out, "https://stayhungryasi.com"], check=True, stdout=subprocess.DEVNULL)
    for d in ("en", "ko", "es", "ja", "data"):
        shutil.copytree(os.path.join(out, d), os.path.join(ROOT, d), dirs_exist_ok=True)
    for f in ("index.html", "404.html", "sitemap.xml", "robots.txt"):
        shutil.copy(os.path.join(out, f), ROOT)
    shutil.rmtree(os.path.join(ROOT, "r")); shutil.copytree(os.path.join(out, "r"), os.path.join(ROOT, "r"))
    print("hub rebuilt")


if __name__ == "__main__":
    main()
