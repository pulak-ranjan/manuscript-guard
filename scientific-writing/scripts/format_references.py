#!/usr/bin/env python3
"""Format references, or a whole manuscript, in a named citation style.

  format_references.py --find plant             search the style names
  format_references.py refs.json --style apa    print the reference list
  format_references.py refs.json --style ieee --manuscript paper.md -o paper.docx
                                                fill in [@id] citations too

References are CSL JSON or BibTeX. --style takes a short name (below), any style
id from --find, or a path to a .csl file.
Needs pandoc, and for named styles: pip install citeproc-py-styles
"""
import argparse, glob, os, subprocess, sys, tempfile
import xml.etree.ElementTree as ET

NS = "{http://purl.org/net/xbiblio/csl}"
SHORT = {
    "vancouver": "nlm-citation-sequence", "nlm": "nlm-citation-sequence",
    "ama": "american-medical-association", "acs": "american-chemical-society",
    "mla": "modern-language-association", "chicago": "chicago-author-date",
    "harvard": "harvard-cite-them-right", "cse": "cse-name-year",
    "aip": "american-institute-of-physics", "aps": "american-physics-society",
    "rsc": "royal-society-of-chemistry", "lancet": "the-lancet",
}
NAME_OPTIONS = ("and", "delimiter-precedes-et-al", "delimiter-precedes-last", "et-al-min",
                "et-al-use-first", "et-al-use-last", "initialize", "initialize-with",
                "name-as-sort-order", "sort-separator")


def style_dir():
    try:
        import citeproc_styles
    except ImportError:
        sys.exit("Named styles need: pip install citeproc-py-styles\nOr pass a path to a .csl file.")
    return os.path.join(os.path.dirname(citeproc_styles.__file__), "styles")


def find(word):
    root = style_dir()
    ids = {os.path.basename(p)[:-4] for p in glob.glob(os.path.join(root, "**", "*.csl"), recursive=True)}
    words = word.lower().split()
    return sorted((i for i in ids if all(w in i for w in words)), key=lambda i: (len(i), i))


def resolve(name):
    if name.lower().endswith(".csl"):
        if not os.path.isfile(name):
            sys.exit(f"No such style file: {name}")
        return name
    key = SHORT.get(name.lower(), name.lower().replace(" ", "-"))
    root = style_dir()
    for path in (os.path.join(root, key + ".csl"), os.path.join(root, "dependent", key + ".csl")):
        if os.path.isfile(path):
            parent = [l.get("href") for l in ET.parse(path).iter(NS + "link") if l.get("rel") == "independent-parent"]
            return resolve(parent[0].rsplit("/", 1)[-1]) if parent else path
    near = find(name.lower().replace("-", " "))[:8]
    sys.exit(f"No style called {name!r}." + (" Close: " + ", ".join(near) if near else " Try --find."))


def prepared(path, out):
    """Copy the style, moving name options from <style> down to each <name>.

    CSL lets <style> set defaults for <name>. Some pandoc versions ignore them,
    which gives "J. D. Watson" where AMA and NLM need "Watson JD".
    """
    ET.register_namespace("", NS[1:-1])
    tree = ET.parse(path)
    root = tree.getroot()
    parts = [n for n in (root.find(NS + "citation"), root.find(NS + "bibliography")) if n is not None]

    def movable(k):
        return k in root.attrib and not any(k in n.attrib for n in parts)

    moves = {k: root.get(k) for k in NAME_OPTIONS if movable(k)}
    if movable("name-delimiter"):
        moves["delimiter"] = root.get("name-delimiter")
    if moves:
        shorthand = {n for s in root.iter(NS + "substitute") for n in s.iter(NS + "names") if len(n) == 0}
        for names in list(root.iter(NS + "names")):
            if names in shorthand:              # takes its format from the parent
                continue
            name = names.find(NS + "name")
            if name is None:
                name = ET.Element(NS + "name")
                names.insert(0, name)
            for k, v in moves.items():
                name.attrib.setdefault(k, v)
    tree.write(out, encoding="utf-8", xml_declaration=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("references", nargs="?")
    ap.add_argument("--style"); ap.add_argument("--find", metavar="WORDS")
    ap.add_argument("--manuscript", help="Markdown or LaTeX file with citations")
    ap.add_argument("-o", "--output", help=".docx, .md, .html, .tex or .txt (default: print text)")
    a = ap.parse_args()
    if a.find:
        hits = find(a.find)
        print("\n".join(hits[:40]) or "No match.")
        if len(hits) > 40: print(f"... and {len(hits) - 40} more")
        return 0
    if not (a.references and a.style):
        ap.error("give a references file and --style, or use --find")
    path = resolve(a.style)
    with tempfile.TemporaryDirectory() as tmp:
        csl = os.path.join(tmp, "style.csl"); prepared(path, csl)
        cmd = ["pandoc", "--citeproc", "--wrap=none", "--csl", csl, "--bibliography", a.references]
        if a.manuscript:
            src = os.path.abspath(a.manuscript)
        else:
            src = os.path.join(tmp, "all.md")
            with open(src, "w") as f: f.write('---\nnocite: "@*"\n---\n')
        cmd += ["-o", a.output, "-s"] if a.output else ["-t", "plain"]
        if a.output and a.output.lower().endswith(".txt"): cmd += ["-t", "plain"]
        if a.output and a.output.lower().endswith((".md", ".markdown")):
            # without this, pandoc writes the [@id] keys back instead of the formatted citations
            cmd += ["-t", "markdown-citations-fenced_divs-native_divs-bracketed_spans-native_spans-raw_attribute-raw_html"
                    "-simple_tables-multiline_tables-grid_tables+pipe_tables"]
        try:
            r = subprocess.run(cmd + [src], capture_output=True, text=True)
        except FileNotFoundError:
            sys.exit("This script needs pandoc: https://pandoc.org/installing.html")
    sys.stdout.write(r.stdout); sys.stderr.write(r.stderr)
    print(f"Style: {os.path.basename(path)}", file=sys.stderr)
    # pandoc only warns when a citation key is missing; treat that as a failure
    return r.returncode or (1 if "not found" in r.stderr else 0)


if __name__ == "__main__":
    sys.exit(main())
