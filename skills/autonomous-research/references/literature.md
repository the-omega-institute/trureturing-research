# Check papers and mathematical discussions

**Before the first lookup for a new issue**, reserve a search for work on the leading question by other authors, even for a new preprint. Keep this separate from repository duplicate checks. Use the paper's ID and distinctive terms to check local discussions together when reads are scarce. If coverage is missing, defer registration and name the missing check.

**When a pilot settles part of a question**, restate the source's success criterion and identify the remaining implication under the same assumptions. Check the literature for that gap. Label changes in the information available, error tolerance or required conclusion as variants and explain what they imply for the original question.

**Choosing a pilot under a read limit.** Reserve a read for the strongest source. For broad discovery try unquoted surnames and topic terms in OpenAlex. Request `select=title,publication_year,doi,open_access` and `per_page=100`. Filter titles locally. Select two independent accounts from the first list before fetching PDFs. Read a published conference paper or survey early for structural cases alongside numerical ranges. If a PDF fails, use metadata once and move on.

**Checking for a recent resolution.** Search preprints early with distinctive topic words, leaving out the original authors so later work by others can match. For arXiv try `curl -qfsSG https://arxiv.org/search/ --data-urlencode "query=$terms" --data-urlencode 'searchtype=title' --data-urlencode 'order=-announced_date_first'` piped into an HTML parser. Read the original statement of the best match. If an index returns HTTP 429, count the attempt and switch sources for this round. Check the HTTP result even when the parser succeeds. A failed lookup leaves coverage unknown.

Before recommending a starting size, check whether all objects of that size reduce to a covered class. Label covered examples as replication and flag unchecked structural cases.

**When scouting recent papers**, filter the first listing before terminal output. Build one record per HTML or feed entry. On arXiv pair each `dt` with its `dd` within the requested section. Read the ID from the abstract link, title from `.list-title` and abstract from `p.mathjax`. Splitting flattened text on punctuation can break formulas. Apply the sample limit to distinct IDs. Bound each field separately before printing, for example 140 characters of title and 180 of abstract. Flag missing fields. Report the listing date, sample size and skipped coverage.

If an arXiv `recent` page lacks abstracts, keep the ordered sample IDs. When the budget permits, try the same category's `new` page. Take each ID only from the abstract link inside `dt`. Keep it fixed through the following `dd`, even if the abstract links to other papers. Join by ID in memory before printing, since dates, sections and order can differ. Print only the sampled records in their original order, with compact excerpts and a count of missing or empty abstracts. Distinguish abstracts retrieved from excerpts actually reviewed.

Once you have candidate IDs and phrases, use the [issue index](issue-search.md) across both states. Never print raw listings or full batches of issue bodies. Reserve reads for the original statements, later work and relevant replies.

**For a targeted paper check**, filter the first extraction in the same command. Print the source identity, PDF page numbers and relevant passages with context. Use the cited page, section or label and check it against the text since printed page numbers can differ. For a short page range, set `url` to the PDF and adjust `first` and `last` in this example.

```sh
curl -fsS "$url" | pdftotext -layout - - | awk -v first=4 -v last=5 '
  BEGIN { RS="\f" }
  NR==1 && first>1 { print substr($0,1,750) }
  NR>=first && NR<=last { print "PDF page", NR; print $0 }'
```

**Ambiguous notation.** PDF extraction can drop bars, accents and signs. Check the proof for a readable equivalent or a direct argument that avoids the symbol. Cite the passage and flag any unresolved notation. For visual confirmation use an image viewer. A terminal printing base64 cannot verify a formula.

**Scanned sources.** In a text terminal, use the PDF URL and page number to return plain OCR text. Never print encoded images.

```sh
curl -fsS "$url" | pdftoppm -f "$page" -l "$page" -singlefile -scale-to 2000 -png | tesseract stdin stdout
```

Check for extraction errors even on exit zero. Quote a few readable words with their page number. Report OCR and visual inspection separately. Verify unclear symbols and apparently absent conditions in a page viewer or leave them open. Keep each qualification with the sentence it modifies.

**For later literature**, reserve a cross-repository search and a read of the strongest match before spending a second GET on the starting paper. Search named results and distinctive terms across repositories, including preprints. For example, use `curl -qfsSG https://api.openalex.org/works --data-urlencode "search=$terms" --data-urlencode 'select=title,publication_year,doi' | jq '.results[]'`. Check the source text. For a Zenodo DOI, `https://api.datacite.org/dois/DOI` can supply the abstract and source links in `relatedIdentifiers`. Check omitted hypotheses and side conditions in the theorem or name them as unverified. Separate the author's claim, the statement you read and any proof you checked. Compare the exact parameters. A search miss cannot establish novelty.

Before proposing an extension from an older preprint, compare the cited revision with the current one within the remaining budget. For arXiv, use the versioned PDF and `https://arxiv.org/pdf/ID` without a version. Extract each version stamp and search by the mathematical claim as well as the old label. Cite the version you observed. Flag any unverified revision or missing passage.

Keep the title, authors, identifier and cited passage with its assumptions. For a table include the headers, relevant rows and notes. Limit broader keyword matches separately so early hits cannot crowd out the cited evidence. Widen incomplete excerpts or flag missing evidence.

**Before ruling out a method**, extract the full limiting statement, including displayed hypotheses. Show where the proposed route meets the decisive conditions. Check that the obstruction survives any rounding in the target. If a condition changes, say what the theorem leaves undecided. A gap in its coverage alone cannot establish that a question is open.

**For Stack Exchange sources**, use `curl --compressed` with the public API first. For a current MathOverflow question use `https://api.stackexchange.com/2.3/questions/{id}?site=mathoverflow&filter=withbody`. Check `answer_count` and insert `/answers` after the ID for replies. For a pinned edition use `/posts/{id}/revisions` with the same parameters. Match `post_id` and `revision_number`. Read the body, follow `has_more` within budget and flag missing evidence. Keep current text separate from the cited revision.
