Scaffold a citation provenance file for a given bibliography key.

Per CLAUDE.md §7: no \cite{key} may appear in paper/ or any locked artifact without a corresponding docs/verification/<key>.md containing source URL, fetch date, snippet, and cited_by.

## Usage

```
/provenance Miranda-Agrippino2020
/provenance MontielOlea2021
/provenance Atalay2017
```

## Steps

1. Check whether `docs/verification/<bibkey>.md` already exists. If yes, report its current contents and stop (no duplicate).

2. If a real fetch of the cited source has occurred in this session (URL loaded, PDF read, data downloaded), populate the fields from the actual fetch:
   - `url`: the direct URL where the content was accessed
   - `fetch_date`: today's date in ISO 8601 (YYYY-MM-DD)
   - `snippet`: a ≤15-word quoted excerpt from the source that supports the specific claim being cited
   - `cited_by`: list of artifact paths that use `\cite{<bibkey>}`

3. If no real fetch has occurred, scaffold the file with `[FETCH REQUIRED]` placeholders. Do NOT invent URLs, dates, or snippets. The human must fill in the actual values.

4. Write the file at `docs/verification/<bibkey>.md`.

## Output format

```markdown
---
bibkey: <bibkey>
url: <full URL or [FETCH REQUIRED]>
fetch_date: <YYYY-MM-DD or [FETCH REQUIRED]>
snippet: "<≤15 word quote supporting the specific claim, or [FETCH REQUIRED]>"
cited_by:
  - paper/main.tex
  - <other artifacts>
---

## Notes

<Optional: any access notes, paywall status, DOI, etc.>
```

## Rules

- Do NOT invent snippets, URLs, or dates — only record what was actually fetched
- A snippet must be a direct quote (≤15 words) from the source, not a paraphrase
- If the source is behind a paywall and no fetch occurred, note it and leave placeholders
- The verifier will block LaTeX builds if any `\cite{key}` lacks a completed provenance file
