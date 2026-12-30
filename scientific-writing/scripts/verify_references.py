#!/usr/bin/env python3
"""Check that references exist and match their published record.

  verify_references.py refs.bib                       look up in Crossref/DataCite
  verify_references.py refs.json --records found.json compare with records you
                                                      fetched another way (no network)
Input is CSL JSON, or BibTeX if pandoc is installed. The --records file is
{"reference id": record}, where record is a Crossref "message" or a CSL item.
Use null for a reference you searched for and did not find.

Exit code: 0 all verified, 1 something needs attention, 2 bad input.
"""
import argparse, difflib, html, json, re, subprocess, sys, unicodedata
import urllib.error, urllib.parse, urllib.request

AGENT = "scientific-writing-skill/1.0"
SERIOUS = ("retraction", "withdrawal", "removal", "expression_of_concern", "expression-of-concern")


def load(path):
    if path.lower().endswith(".bib"):
        try:
            out = subprocess.run(["pandoc", "-f", "bibtex", "-t", "csljson", "--", path],
                                 capture_output=True, text=True)
        except FileNotFoundError:
            sys.exit("Reading .bib needs pandoc. Convert the file to CSL JSON instead.")
        if out.returncode:
            print(out.stderr, file=sys.stderr)
            sys.exit(2)
        return json.loads(out.stdout)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else [data]


def norm(s):
    s = re.sub(r"<[^>]+>", "", html.unescape(str(s or "")))
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return " ".join(re.findall(r"\w+", s))


def first(v):
    return (v[0] if v else "") if isinstance(v, list) else (v or "")


def titles(r):
    main, sub = first(r.get("title")), first(r.get("subtitle"))
    main = re.sub(r"^\W*(retracted|withdrawn)( article)?\W*:\s*", "", main, flags=re.I)
    return [norm(main)] + ([norm(f"{main} {sub}")] if sub else [])


def years(r):
    found = set()
    for k in ("issued", "published", "published-print", "published-online"):
        parts = (r.get(k) or {}).get("date-parts") or [[None]]
        if parts[0] and parts[0][0]:
            found.add(int(parts[0][0]))
    return found


def authors(r):
    return [norm(a.get("family") or a.get("literal") or a.get("name")) for a in r.get("author") or []]


def pages(r):
    p = str(r.get("page") or "").replace("\u2013", "-").replace("--", "-").replace(" ", "")
    a, _, b = p.partition("-")
    if b and len(b) < len(a) and a.isdigit() and b.isdigit():
        b = a[: len(a) - len(b)] + b          # 737-8 means 737-738
    return a, b


def clean_doi(d):
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", str(d or "").strip(), flags=re.I).lower()


def similarity(a, b):
    return max(difflib.SequenceMatcher(None, x, y).ratio() for x in titles(a) for y in titles(b))


def compare(ref, rec):
    """Return (problems, notes)."""
    bad, notes = [], []
    mine, theirs = titles(ref), titles(rec)
    if not mine[0]:
        bad.append("reference has no title")
    elif not theirs[0]:
        notes.append("the record has no title to compare")
    elif similarity(ref, rec) < 0.9:
        if any(len(x) > 20 and (y.startswith(x) or x.startswith(y)) for x in mine for y in theirs):
            notes.append(f"title is shortened; full title: {first(rec.get('title'))}")
        else:
            bad.append(f"title differs; record says: {first(rec.get('title'))}")
    a, b = authors(ref), authors(rec)
    if a and b:
        if a[0] != b[0]:
            bad.append(f"first author differs; record says: {b[0]}")
        elif len(a) != len(b):
            notes.append(f"{len(a)} authors listed, record has {len(b)}")
        elif a != b:
            bad.append("author names or order differ from the record")
    elif b:
        bad.append("reference has no authors")
    y, z = years(ref), years(rec)
    if y and z and not y & z:
        msg = f"year is {min(y)}, record says {'/'.join(map(str, sorted(z)))}"
        (notes if min(abs(i - j) for i in y for j in z) == 1 else bad).append(msg)
    elif z and not y:
        bad.append("reference has no year")
    for k in ("volume", "issue"):
        if ref.get(k) and rec.get(k) and norm(ref[k]) != norm(rec[k]):
            bad.append(f"{k} is {ref[k]}, record says {rec[k]}")
    p, q = pages(ref), pages(rec)
    if p[0] and q[0] and (p[0] != q[0] or (p[1] and q[1] and p[1] != q[1])):
        bad.append(f"pages are {ref['page']}, record says {rec['page']}")
    d, e = clean_doi(ref.get("DOI")), clean_doi(rec.get("DOI"))
    if d and e and d != e:
        bad.append(f"DOI is {d}, record says {e}")
    elif e and not d:
        notes.append(f"DOI to add: {e}")
    return bad, notes


def notices(rec):
    """Retractions, concerns and corrections that apply to this work."""
    out = []
    for u in rec.get("updated-by") or []:
        out.append((str(u.get("type", "update")).lower(), u.get("DOI", "")))
    if re.match(r"\W*(retracted|withdrawn)\b", first(rec.get("title")), re.I):
        out.append(("retraction", "marked in the title"))
    return out


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def from_datacite(a):
    y = a.get("publicationYear")
    return {"DOI": a.get("doi"), "title": (a.get("titles") or [{}])[0].get("title"),
            "author": [{"family": c.get("familyName") or c.get("name")} for c in a.get("creators") or []],
            "issued": {"date-parts": [[y]]} if y else {}}


def lookup(ref):
    """Return a record, or None if the databases answered and had no match."""
    doi = clean_doi(ref.get("DOI"))
    if doi:
        q = urllib.parse.quote(doi, safe="/")
        for url, pick in ((f"https://api.crossref.org/works/{q}", lambda d: d["message"]),
                          (f"https://api.datacite.org/dois/{q}", lambda d: from_datacite(d["data"]["attributes"]))):
            try:
                return pick(get(url))
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    raise
        return None
    who = (ref.get("author") or [{}])[0]
    text = f"{first(ref.get('title'))} {who.get('family', '')}".strip()
    if not text:
        return None
    hits = get("https://api.crossref.org/works?rows=5&query.bibliographic="
               + urllib.parse.quote(text))["message"]["items"]
    hits = [h for h in hits if first(h.get("title"))]
    best = max(hits, key=lambda h: similarity(ref, h), default=None)
    return best if best and similarity(ref, best) >= 0.85 else None


def check(ref, records):
    rid = str(ref.get("id", "?"))
    try:
        if records is not None:
            if rid not in records:
                return rid, "UNCHECKED", ["no record supplied"], [], None
            rec = records[rid]
        else:
            rec = lookup(ref)
    except (OSError, ValueError, KeyError) as e:
        return rid, "UNCHECKED", [f"lookup failed: {e}"], [], None
    if rec is None:
        why = "DOI is not registered with Crossref or DataCite" if ref.get("DOI") else "no matching record"
        return rid, "NOT FOUND", [why], [], None
    if "message" in rec:
        rec = rec["message"]
    bad, notes = compare(ref, rec)
    found = notices(rec)
    serious = [n for n in found if n[0] in SERIOUS]
    notes += [f"{t}: {d}" for t, d in found if (t, d) not in serious]
    if serious:
        return rid, "RETRACTED OR FLAGGED", [f"{t}: {d}" for t, d in serious] + bad, notes, rec
    return rid, "MISMATCH" if bad else "VERIFIED", bad, notes, rec


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("references")
    ap.add_argument("--records", help="JSON of records fetched another way; no network is used")
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    a = ap.parse_args()
    try:
        refs = load(a.references)
        records = json.load(open(a.records, encoding="utf-8")) if a.records else None
    except (OSError, ValueError) as e:
        print(f"Can't read input: {e}", file=sys.stderr)
        return 2
    seen, results = {}, []
    for ref in refs:
        rid, status, bad, notes, rec = check(ref, records)
        for key in filter(None, {clean_doi(ref.get("DOI")), titles(ref)[0]}):
            if key in seen and seen[key] != rid:
                notes.append(f"possible duplicate of {seen[key]}")
                break
            seen.setdefault(key, rid)
        results.append({"id": rid, "status": status, "problems": bad, "notes": notes,
                        "record_doi": clean_doi(rec.get("DOI")) if rec else None})
    if a.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for r in results:
            print(f"{r['status']:<21} {r['id']}")
            for p in r["problems"]:
                print(f"    problem: {p}")
            for n in r["notes"]:
                print(f"    note: {n}")
        ok = sum(r["status"] == "VERIFIED" for r in results)
        print(f"\n{ok} of {len(results)} verified against a record. This doesn't show that a source supports the claim citing it.")
    return 0 if all(r["status"] == "VERIFIED" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
