# Verifying references

## Step 1: list them

Turn the reference list into CSL JSON (format in formatting-references.md), or export .bib from the reference manager. Copy details exactly as the author gave them, errors included. The aim is to find errors, so don't fix them here.

Also cross-check the text: every citation has an entry, and every entry is cited.

## Step 2: compare with the record

```
python3 scripts/verify_references.py refs.json
```

It looks up Crossref, then DataCite, and compares title, authors, year, volume, issue, pages and DOI.

**When the network is blocked**, fetch each record with a web tool:

- With a DOI: `https://api.crossref.org/works/<DOI>`, or `https://api.datacite.org/dois/<DOI>` for datasets and preprints
- Without one: `https://api.crossref.org/works?rows=5&query.bibliographic=<title and author>`
- Then PubMed, the publisher's page, a library catalogue or a web search

Ask for the title, authors, journal, volume, issue, page, issued, DOI and the full `updated-by` list. Save what came back as `{"ref id": {record}}`, with `null` for one you searched for and didn't find, then run with `--records found.json`. Leave out any reference you didn't look up. Never fill in a record from memory.

A web tool may return a stored copy. If it gives a date, include it in the report, because a retraction could be newer.

| Status | Meaning | Action |
|---|---|---|
| VERIFIED | Details match a record | Go to step 3 |
| MISMATCH | A record exists but details differ | List each difference. Several at once may mean the wrong paper or an invented one |
| RETRACTED OR FLAGGED | Retraction, withdrawal or expression of concern | Tell the author first. Suggest removing it, or citing it openly as retracted |
| NOT FOUND | No match in the databases | Search further before judging |
| UNCHECKED | The lookup didn't happen | Say so. Never count it as verified |

**Not found doesn't mean fake.** Books, theses, reports, older papers, regional journals and conference papers are often missing from these databases. Search the title in quotes, the publisher and library catalogues. If nothing turns up, say "I couldn't find this" and ask the author for a copy or link.

**Expect false alarms.** In a 2026 test of five citation checkers, every one flagged many genuine references and missed some bad ones. Check each flagged reference by hand in a second source, such as OpenAlex, Semantic Scholar or PubMed, before telling the author it is wrong.

**Signs of an invented reference:** a DOI that belongs to a different paper, real authors with a title they never wrote, a volume that doesn't fit the year, or pages outside the issue.

**Retractions:** Crossref's `updated-by` field includes Retraction Watch data. An empty field isn't a guarantee, so for a key source also check the publisher's page.

**Preprints:** if a peer-reviewed version exists, suggest citing it, and check that the cited result is still in it.

## Step 3: check that it supports the claim

For each citation, write down the claim the sentence makes, then find the passage in the source.

- Same finding, direction and size?
- Same population, species, material or conditions?
- Causal claim from a study that shows only association?
- Original finding, or a review repeating someone else's? Cite the original where possible.
- Result, or a speculation from the discussion?
- With several citations on one sentence, does each support the part it is attached to?

Give a verdict: *supports*, *partly supports*, *doesn't support* or *couldn't access*. Say whether you read the full text or only the abstract, and where the evidence is. Quote only a few words. If there are too many to check in full, start with those that carry the main argument and say which you left.
