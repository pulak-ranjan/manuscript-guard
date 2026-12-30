# Formatting references

## Keep references as data

```json
[
  {
    "id": "watson1953",
    "type": "article-journal",
    "title": "Molecular structure of nucleic acids",
    "author": [{"family": "Watson", "given": "J. D."}, {"family": "Crick", "given": "F. H. C."}],
    "container-title": "Nature",
    "volume": "171", "issue": "4356", "page": "737-738",
    "issued": {"date-parts": [[1953, 4, 25]]},
    "DOI": "10.1038/171737a0"
  }
]
```

- Common types: `article-journal`, `book`, `chapter`, `paper-conference`, `thesis`, `report`, `webpage`, `dataset`, `software`, `article` (preprint). Crossref says `journal-article`, so change that to `article-journal`.
- Write titles in sentence case and keep capitals for proper nouns, gene names and acronyms. Styles that need title case add it.
- Use `{"literal": "World Health Organization"}` for an organisation.
- Add `accessed` for web pages, `publisher` for books and reports, and `container-title-short` with the official abbreviation for styles that abbreviate journal names. Never guess an abbreviation.
- Leave out a field you don't know, and tell the author what is missing.

## Styles

Short names: `apa`, `vancouver` (or `nlm`), `ieee`, `nature`, `science`, `cell`, `ama`, `acs`, `harvard`, `chicago`, `mla`, `cse`, `rsc`, `aip`, `aps`, `lancet`, `bmj`, `plos`. For anything else use `--find "journal name"`.

- **Vancouver** is a family. The default follows NLM, with six authors and then et al. Journals differ, so prefer the journal's own style.
- **Harvard** isn't one standard. The default is Cite Them Right. Ask which version the university wants.
- **Chicago** defaults to author-date. For footnotes, search with `--find "chicago notes"`.
- If a journal isn't listed, use the style its author guidelines name.

Style files can lag behind a journal, so compare one entry of each type with a recent article or the guidelines.

## Citations in the text

In Markdown, write `[@watson1953]`, `[@watson1953; @smith2020]`, or `@watson1953 showed` for a named author. Then run with `--manuscript` and `-o paper.docx`. The script fails if a citation has no matching reference.

If the user has a Word file with live Zotero, Mendeley or EndNote fields, don't replace them with plain text. Give corrected details to enter in the reference manager, and tell them which style to select there.

## Without the script

Format by hand and say so. Find the style's official example for each reference type and copy its order, punctuation, italics, author limit and DOI form exactly. Then check every entry for:

- the same order throughout (alphabetical or by first citation)
- the same author limit and use of et al.
- journal names all in full or all abbreviated
- the same page range and DOI form
- every citation in the text matched to one entry, and the reverse
