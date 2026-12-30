#!/usr/bin/env python3
"""List changes in meaning between an original text and its edited version.

  compare_edit.py original.txt edited.txt [--json]

Lines up matching sentences, even if they were split or merged, and reports
changes to numbers, citations, hedges, certainty, cause, frequency, quantity,
precision, degree, negation, scope and tense, plus sentences added or removed.
It reads words, not meaning: each line is something to check, not an error, and
a clean result doesn't prove the meaning is the same. Standard library only.

Exit code: 0 nothing to check, 1 something to check, 2 bad input.
"""
import argparse, json, re, sys
from collections import Counter

# label -> list of (name shown, pattern). Forms of one word share a name.
WORDS = {
    "hedge": [("may", r"may"), ("might", r"might"), ("could", r"could"), ("can", r"can"),
              ("possible", r"possibl[ey]|perhaps"), ("probable", r"probabl[ey]|likely|unlikely"),
              ("potential", r"potential(?:ly)?"), ("suggest", r"suggest\w*"), ("indicate", r"indicat(?:e|es|ed|ing)"),
              ("appear", r"appear(?:s|ed)?|seem(?:s|ed)?|apparently"), ("tend", r"tend(?:s|ed)?"),
              ("hypothesise", r"hypothesi[sz]e\w*|speculat\w+")],
    "certainty": [("will", r"will"), ("must", r"must"), ("prove", r"prov(?:e|es|ed|en|ing)"),
                  ("demonstrate", r"demonstrat\w+"), ("show", r"show(?:s|ed|n|ing)?"), ("confirm", r"confirm\w*"),
                  ("establish", r"establish(?:es|ed|ing)?"),
                  ("clear", r"clearly|definitely|certainly|undoubtedly|conclusively|unequivocally")],
    "cause or association": [("cause", r"caus(?:e|es|ed|ing)"), ("lead to", r"(?:lead|leads|led|leading) to"),
                             ("result in", r"result(?:s|ed|ing)? in"), ("because", r"because|due to|owing to"),
                             ("drive", r"driv(?:es|en|ing)|drove"),
                             ("associate", r"associat(?:ed|ion|ions)"), ("correlate", r"correlat\w+"),
                             ("link", r"link(?:s|ed)?"), ("relate", r"related to")],
    "frequency": [(w, w) for w in ("always", "often", "usually", "sometimes", "rarely", "frequently",
                                   "generally", "typically", "occasionally")],
    "quantity": [(w, w) for w in ("all", "every", "most", "many", "some", "few", "several", "both", "none", "any")],
    "precision": [("approximately", r"about|approximately|roughly|around|nearly|almost|circa"), ("exactly", r"exactly|precisely")],
    "degree": [(w, w) for w in ("slightly", "slight", "modestly", "modest", "moderately", "moderate", "markedly", "marked",
                                "substantially", "substantial", "strongly", "strong", "weakly", "weak", "greatly",
                                "dramatically", "dramatic", "significantly", "significant", "partly", "partially", "completely", "fully")],
    "negation": [("not", r"not|cannot|\w+n't"), ("no", r"no|without|neither|nor"), ("never", r"never")],
    "scope": [("only", r"only|solely"),
              ("in this study", r"in (?:this|the present|our|these) (?:\w+ )?(?:study|sample|cohort|trial|experiment|population|patients|participants|dataset|setting|settings|data)"),
              ("under these conditions", r"under (?:these|the tested|our) (?:\w+ )?conditions")],
}
WORDS = {k: [(n, re.compile(rf"(?<![\w-])(?:{p})(?![\w-])", re.I)) for n, p in v] for k, v in WORDS.items()}
PAST = re.compile(r"\b(?:was|were|had|did)\b", re.I)
PRESENT = re.compile(r"\b(?:is|are|has|have|does|do)\b", re.I)
CAVEAT = re.compile(r"\b(?:do(?:es)? not (?:establish|prove|show|demonstrate|imply)|did not (?:test|assess|examine|establish)|"
                    r"cannot (?:be|rule|establish|conclude|determine)|should not be (?:interpreted|taken|read)|"
                    r"remains? (?:unclear|unknown|to be)|caution)", re.I)
CITE = re.compile(r"\\\w*cite\w*\*?(?:\[[^\]]*\])*\{([^}]+)\}|\[((?:-?@[^\]]+)|(?:\d+(?:\s*[-,;]\s*\d+)*))\]"
                  r"|\(((?:[^()]*?[A-Z][^()]*?,?\s(?:1[89]|20)\d\d[a-z]?)[^()]*)\)")
UNIT = (r"%|\u00b0\s?[CF]|[\u00b5\u03bcumkcdnpM]?(?:g|m|L|l|M|s|mol|Hz|Pa|V|A|W|J)(?:/\w+)?|mmHg|ppm|bp|kb|Da|kDa|"
        r"min|h|hours?|days?|weeks?|months?|years?")
NUMBER = re.compile(rf"(?<![\w.])(-?\d[\d,]*\.?\d*|-?\.\d+)(?:\s?({UNIT})(?![\w]))?")
SPELLED = {w: str(i) for i, w in enumerate("two three four five six seven eight nine ten eleven twelve".split(), 2)}
STOP = set("the a an of in on to and or for with by from at as is are was were be been that this these those it its we our".split())


def clean(t):
    for a, b in (("\u2212", "-"), ("\u2013", "-"), ("\u2019", "'"), ("\u00a0", " "), ("\u2009", " ")):
        t = t.replace(a, b)
    return re.sub(r"(?<=\d)-(?=\d)", " to ", t)          # 5-10 is a range, not minus 10


def sentences(t):
    t = re.sub(r"\b(et al|e\.g|i\.e|vs|cf|ca|approx|Fig|Figs|Eq|Eqs|Ref|Refs|Dr|sp|spp|var|No)\.", r"\1<dot>", t)
    out = []
    for block in re.split(r"\n\s*\n", t):
        out += re.split(r"(?<=[.!?])[\"')\]]*\s+(?=[\"'(\[]*[A-Z0-9\\])", " ".join(block.split()))
    return [s.replace("<dot>", ".") for s in out if re.search(r"\w", s)]


def tokens(s):
    return {w[:6] for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP}


def group(a, b):
    """Link each sentence with its best match both ways; linked sets form groups."""
    ta, tb = [tokens(s) for s in a], [tokens(s) for s in b]

    def score(x, y):
        if not x or not y: return 0
        n = len(x & y)
        return max(2 * n / (len(x) + len(y)), .9 * n / min(len(x), len(y)) if min(len(x), len(y)) > 3 else 0)
    links = set()
    for i, x in enumerate(ta):
        s, j = max(((score(x, y), -abs(i - j), j) for j, y in enumerate(tb)), default=(0, 0, 0))[::2]
        if s >= .4: links.add((i, j))
    for j, y in enumerate(tb):
        s, i = max(((score(x, y), -abs(i - j), i) for i, x in enumerate(ta)), default=(0, 0, 0))[::2]
        if s >= .4: links.add((i, j))
    groups = []
    for i, j in sorted(links):
        hit = [g for g in groups if i in g[0] or j in g[1]]
        merged = ({i}.union(*(g[0] for g in hit)), {j}.union(*(g[1] for g in hit)))
        groups = [g for g in groups if g not in hit] + [merged]
    used_a = set().union(*(g[0] for g in groups)) if groups else set()
    used_b = set().union(*(g[1] for g in groups)) if groups else set()
    groups += [({i}, set()) for i in range(len(a)) if i not in used_a]
    groups += [(set(), {j}) for j in range(len(b)) if j not in used_b]
    return sorted(groups, key=lambda g: min(g[1] or g[0]))


def cites(s):
    out = []
    for m in CITE.finditer(s):
        out += [re.sub(r"\s+", " ", p).strip(" @-") for p in re.split(r"[;,]" if not m[3] else r";", next(filter(None, m.groups())))]
    return [c for c in out if c]


def numbers(s):
    s = CITE.sub(" ", s)
    s = re.sub(r"\b(" + "|".join(SPELLED) + r")\b", lambda m: SPELLED[m[0].lower()], s, flags=re.I)
    out = []
    for n, u in NUMBER.findall(s):
        n = n.replace(",", "").rstrip(".")
        n = re.sub(r"^(-?)\.", r"\g<1>0.", n)
        out.append(n + (u.replace(" ", "").replace("\u03bc", "\u00b5") if u else ""))
    return out


def differ(label, a, b, found):
    x, y = Counter(a), Counter(b)
    lost, new = list((x - y).elements()), list((y - x).elements())
    if lost or new:
        found.append((label, "; ".join(([f"lost {', '.join(lost)}"] if lost else []) + ([f"added {', '.join(new)}"] if new else []))))
    return bool(lost or new)


def compare(before, after):
    A, B = sentences(clean(before)), sentences(clean(after))
    out = []
    for ga, gb in group(A, B):
        a, b = " ".join(A[i] for i in sorted(ga)), " ".join(B[j] for j in sorted(gb))
        found = []
        if not b:
            found.append(("sentence removed", "check that no result, condition or limitation went with it"))
        elif not a:
            found.append(("sentence added", "a new caveat: is it supported by the paper?" if CAVEAT.search(b)
                          else "check that it adds no new claim or fact"))
        elif a != b:
            na, nb = numbers(a), numbers(b)
            if not differ("number", na, nb, found) and na != nb:
                found.append(("number", "same numbers in a different order; check each is with the right item"))
            differ("citation", cites(a), cites(b), found)
            pa, pb = CITE.sub(" ", a), CITE.sub(" ", b)
            for label, words in WORDS.items():
                differ(label, [n for n, p in words for _ in p.findall(pa)], [n for n, p in words for _ in p.findall(pb)], found)
            if len(PAST.findall(pa)) > len(PAST.findall(pb)) and len(PRESENT.findall(pb)) > len(PRESENT.findall(pa)):
                found.append(("tense", "past became present; a finding may now read as a general truth"))
            if len(CAVEAT.findall(pb)) > len(CAVEAT.findall(pa)):
                found.append(("added caveat", "is it supported by the paper?"))
        if found:
            out.append({"before": a, "after": b, "check": [{"type": t, "detail": d} for t, d in found]})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("original"); ap.add_argument("edited"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        before, after = (open(p, encoding="utf-8").read() for p in (a.original, a.edited))
    except (OSError, UnicodeDecodeError) as e:
        print(f"Can't read a text file there: {e}", file=sys.stderr); return 2
    rows = compare(before, after)
    if a.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
    else:
        for r in rows:
            print(f"BEFORE  {r['before'] or '(none)'}\nAFTER   {r['after'] or '(none)'}")
            for c in r["check"]:
                print(f"    {c['type']}: {c['detail']}")
            print()
        print(f"{len(rows)} passage(s) to check." if rows else "Nothing flagged. Still read the claims side by side.")
    return 1 if rows else 0


if __name__ == "__main__":
    sys.exit(main())
