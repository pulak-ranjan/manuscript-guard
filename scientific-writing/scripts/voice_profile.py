#!/usr/bin/env python3
"""Compare the style of a draft with the author's own writing.

  voice_profile.py draft.txt --sample mine.txt

This is not an AI detector and gives no verdict. The numbers show where a draft
differs from this author, so an edit can move towards their habits.
Use a sample from the same kind of text, ideally 300 words or more.
"""
import argparse, re, statistics, sys

MARKERS = ("delv(?:e|es|ed|ing)|intricate|intricacies|interplay|landscape|multifaceted|pivotal|crucial(?:ly)?|underscor(?:e|es|ed|ing)|"
           "showcas(?:e|es|ed|ing)|leverag(?:e|es|ed|ing)|foster(?:s|ed|ing)?|comprehensive|notably|moreover|furthermore|additionally|"
           "utili[sz](?:e|es|ed|ing)|enhanc(?:e|es|ed|ing)|exhibit(?:s|ed|ing)?|align(?:s|ed|ing)?|robust|seamless(?:ly)?|"
           "highlight(?:s|ed|ing)?|realm|tapestry|testament")


def profile(text):
    text = re.sub(r"\\\w+\{[^}]*\}|\[@[^\]]*\]", " ", text)
    words = re.findall(r"[A-Za-z]+(?:['\u2019-][A-Za-z]+)*", text)
    low = [w.lower() for w in words]
    lengths = [n for n in (len(re.findall(r"[A-Za-z]+", s)) for s in re.split(r"(?<=[.!?])\s+|\n\s*\n", text)) if n]
    if len(words) < 50 or not lengths:
        return None
    k = 1000 / len(words)
    rate = lambda p: len(re.findall(p, text, re.I)) * k
    n = 50                                              # moving window, so text length matters little
    windows = [len(set(low[i:i + n])) / n for i in range(len(low) - n + 1)]
    return {
        "words": len(words),
        "sentence length, mean words": statistics.mean(lengths),
        "sentence length, spread (SD)": statistics.pstdev(lengths),
        "word length, mean letters": statistics.mean(len(w) for w in words),
        "variety of words (0 to 1)": statistics.mean(windows),
        "I / we / our, per 1,000 words": rate(r"\b(?:I|we|our|us|my)\b"),
        "stock AI words, per 1,000": rate(rf"\b(?:{MARKERS})\b"),
        "dashes as connectors, per 1,000": rate(r"\u2014|\s\u2013\s|\s--\s"),
        "commas, per 1,000": rate(","),
        "', ...ing' phrases, per 1,000": rate(r", (?:thereby |thus |further )?(?!including|during|according|using)[a-z]+ing\b"),
        "hedges, per 1,000": rate(r"\b(?:may|might|could|possibly|perhaps|probably|likely|suggests?|appears?|seems?)\b"),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft"); ap.add_argument("--sample", help="the author's own writing")
    a = ap.parse_args()
    try:
        got = [profile(open(p, encoding="utf-8").read()) for p in (a.draft, a.sample) if p]
    except (OSError, UnicodeDecodeError) as e:
        print(f"Can't read a text file there: {e}", file=sys.stderr); return 2
    if None in got:
        print("Each text needs at least 50 words.", file=sys.stderr); return 2
    print(f"{'':<34}{'draft':>8}" + (f"{'author':>9}" if a.sample else ""))
    for key in got[0]:
        d = 0 if key == "words" else 2 if "0 to 1" in key else 1
        print(f"{key:<34}" + "".join(f"{g[key]:>{w}.{d}f}" for g, w in zip(got, (8, 9))))
    if min(g["words"] for g in got) < 300:
        print("\nShort text: treat these numbers as rough.")
    print("\nThis doesn't show who wrote the text.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
