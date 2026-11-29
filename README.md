# FTEC5660-HW4

## Homework 4 solution

```mermaid
flowchart TD
    A[HTML reports] --> B[Read cover metadata]
    B --> C[Split prose and labelled table rows]
    C --> D[Build BM25 index]
    Q[Analyst question] --> P[Extract companies, requested year and document type]
    P --> R[Rank evidence within each company]
    D --> R
    R --> S{Eligible evidence and vocabulary coverage?}
    S -->|Yes| T[Interleave up to five chunks]
    T --> G[Fixed DeepSeek generator]
    S -->|No| N[Return empty list]
    N --> F[NOT_FOUND]
```

Each table row keeps its caption, row label, column headers and original cell strings. Each paragraph, list item or table row carries its section heading and source metadata so that a retrieved number retains its company, date and unit. The index uses BM25 with lowercase alphanumeric tokens and light plural normalization. The query parser resolves grammatical name spans against names observed in the HTML headers, skips broker names read from research covers, and preserves unfamiliar company names. Retrieval filters on company and document type, prefers reports matching the requested year, and falls back to passages mentioning that year. It expands executive acronyms, boosts explicit row-label matches, and alternates companies for comparisons. For annual reports, multiple absent topic terms or a weakly supported metric can trigger abstention. Qualified measures such as customer concentration also require related terms in the same passage.

### Public ablation study

Each row changes one component of the preceding configuration. Recall counts questions for which the retrieved passages contain **every** required fact. Kept and rejected measure decisions made before generation. Accuracy uses the supplied generator and grading function on all 60 questions.

| Run | Changed component | Recall@5 (of 46) | Kept (of 46) | Rejected (of 14) | Correct (of 60) |
|---|---|---:|---:|---:|---:|
| B0 | Plain BeautifulSoup text, default recursive splitter, corpus-wide BM25 with lowercase whitespace tokens | 13 | 46 | 0 | 36 |
| V1 | Serialize labelled table rows | 18 | 46 | 0 | 29 |
| V2 | Split into section-labelled paragraphs, list items and table rows | 22 | 46 | 0 | 38 |
| V3 | Tokenize alphanumeric terms and normalize common plurals | 29 | 46 | 0 | 43 |
| V4 | Apply query-based company, document-type and year selection; rank the eligible pool globally | 46 | 46 | 7 | 60 |
| V5 | Alternate ranked results across companies | 46 | 46 | 7 | 60 |
| V6 | Boost explicit row-label matches | 46 | 46 | 7 | 60 |
| V7 | Check evidence coverage before answering | 46 | 46 | 14 | 60 |

Labelling tables in V1 raised complete evidence hits from 13 to 18, yet fewer answers were correct. Changing the text also changes chunk boundaries and BM25 term frequencies. For q004, V1 returned an insufficient context and the model abstained. V2 let individual rows compete directly while retaining their units. V3 reduced sensitivity to punctuation and plural forms. Together these changes raised recall to 29/46.

V4 accounted for the largest gain. For q003, a comparison of two companies' headcounts, V3 missed at least one required fact. Restricting retrieval to the relevant firms, document type and reporting period recovered both. The seven rejections at V4 came from empty eligible pools. V5 tested alternating companies separately: global ranking within the eligible pool already covered both sides of every public comparison. V6 likewise had no measurable gain at the public-set ceiling. V7 rejected the remaining seven unsupported questions while retaining all answerable ones.

### Error analysis and final evaluation

Question q033 asks for revenue from the largest customer. Before V7, ordinary mentions of revenue and customers were enough to retrieve passages, although none disclosed the amount. The generator still answered correctly. The final rule requires terms describing the qualifier to occur together in a passage. This fixed q033, but co-occurrence alone cannot prove that a number belongs to a customer. Conversely, a valid disclosure split across two passages could be rejected.

In the final official public run, all 12 tables earned full credit, all 40 documents passed, and all query fields matched. Retrieval recovered 46/46 complete evidence sets and rejected 14/14 unanswerable questions. The generator answered 60/60 correctly, for an estimated **75/75 automatic points**. A separate development check used 14 paraphrases covering comparison punctuation, ownership phrasing, executive acronyms, broker roles and missing disclosures. All 14 passed both query-field checks and retrieval or abstention checks. These paraphrases informed development and are not a held-out estimate of private-set accuracy.

### Reproduction

Use Python 3.10+ and set `DEEPSEEK_API_KEY` in the environment. The standalone evaluation writes `results.csv`. The ablation writes `ablation_results.csv` with the hit, decision and generated answer for every question in each configuration. Identical question/context pairs reuse their generator response within the ablation.

```sh
python -m pip install -r requirements.txt
python hw4.py --data-folder public_test
python ablation.py
```

## Reflection — What I Would Still Do Myself

The spreadsheet cell that worries me most is the one with a perfectly plausible number in it. In a financial statement, last year's cash balance looks much like this year's. In an event analysis, a rise in retention can look like the effect of the event even when the players who joined were already more likely to stay. An agent can find a number and write a convincing paragraph around it. Ten years from now, I would like to be the person a colleague can ask, “What would make you change your mind?” and get a specific answer.

My ambition to work in finance would still matter to me. What attracts me is the moment a decision has to be made with incomplete information. If a forecast affects whether a business gets financing, someone ought to understand whose assumptions are in the forecast and who carries the loss if they fail. I would like to be known for giving a junior colleague enough time to explain an objection, especially when I have already put my name on the analysis.

One struggle I would keep is making my own first attempt at a difficult question. For a comparison of two companies, I can open both reports, find the line items, and write down the dates and units before asking an agent. That takes a few extra minutes. It gives me an independent observation to bring into the conversation. Outside work, I would also keep the time spent listening to someone work through a decision. Being present while they hesitate is part of being a friend. I would measure who I am by whether people can trust me when keeping a promise becomes inconvenient. I hope a friend could describe me that way without knowing my job title.

Tomorrow I can start small. For my next analysis I will record one assumption that matters, one piece of evidence that could overturn it, and one thing the available data cannot tell me. Then I will ask someone else which of those three they find least convincing. If agents eventually do most of the calculation, I still want curiosity, patience, and a willingness to correct myself to be habits people can count on.
