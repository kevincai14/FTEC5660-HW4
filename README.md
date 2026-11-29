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

Each table row keeps its caption, row label, column headers and original cell strings. Each paragraph, list item or table row carries its section heading and source metadata so that a retrieved number retains its company, date and unit. The index uses BM25 with lowercase alphanumeric tokens and light plural normalization. The query parser reads company names from grammatical cues, including companies absent from the corpus. Retrieval selects the requested document type and company, prefers the report for the requested year, and otherwise searches for that year in the text. It boosts matching row labels and interleaves results for comparisons so that both sides receive space. Missing eligible documents trigger abstention. Annual-report questions also undergo a vocabulary check for terms missing from the eligible passages.

### Public ablation study

Each row changes one component of the preceding configuration. Recall counts questions for which the retrieved passages contain **every** required fact. Kept and rejected measure decisions made before generation. Accuracy uses the supplied generator and grading function on all 60 questions.

| Run | Changed component | Recall@5 (of 46) | Kept (of 46) | Rejected (of 14) | Correct (of 60) |
|---|---|---:|---:|---:|---:|
| B0 | Plain BeautifulSoup text, default recursive splitter, corpus-wide BM25 over lowercase whitespace tokens | 13 | 46 | 0 | 36 |
| V1 | Serialize labelled table rows before applying the same splitter | 18 | 46 | 0 | 29 |
| V2 | Switch to section-labelled paragraph, list-item and table-row chunks | 22 | 46 | 0 | 39 |
| V3 | Replace whitespace tokenization with alphanumeric tokenization and plural normalization | 29 | 46 | 0 | 42 |
| V4 | Replace corpus-wide search with structured per-company retrieval | 46 | 46 | 7 | 60 |
| V5 | Boost explicit table-row matches | 46 | 46 | 7 | 60 |
| V6 | Enable the annual-report vocabulary check | 46 | 46 | 13 | 60 |

B0 uses the prescribed splitter defaults. V1 repeats years and headers alongside each value, changing both chunk boundaries and term frequencies. Five more questions met the evidence criterion overall, but seven fewer answers were correct. For example, q004 changed from a correct company to `NOT_FOUND`. The two metrics ask different questions, and a correct comparison answer alone does not establish retrieval of both figures. V2 narrows each passage to a financial row or prose unit. A row can now rank on its own and keeps its unit. V3 removes punctuation boundaries from keyword matching and adds seven complete evidence hits.

V4 produced the largest recall increase, from 29 to 46. In q003, comparing year-end headcount, V3 missed the complete evidence and the generator abstained. V4 retrieved evidence for both companies and answered correctly. The result measures structured retrieval as a component, including its company/year/type constraints and merging policy. V5 produced no additional public hits or correct answers, with both metrics already at their ceiling. V6 recovered six further explicit rejections and preserved every answerable question.

### Error analysis and final evaluation

The remaining retrieval error was q033, asking for the revenue earned from the largest single customer. The report discusses revenue and customers. Words can appear across eligible passages without any passage disclosing the requested relationship or amount. The vocabulary check accepted the question, but the fixed generator returned `NOT_FOUND`. A future evidence check could require the customer concentration and a numeric disclosure to appear in the same passage. A stricter check would need testing on legitimate questions that join evidence across passages.

On a fresh checkout with the submitted implementation, all 12 public tables received full credit, all 40 documents passed, and all query fields were correct. The runner reported 46/46 complete evidence hits, 13/14 explicit rejections, 60/60 correct final answers and **74.29/75** estimated automatic points. Private-set performance is unknown. Alternate phrasing, unseen corporate name structures and synonyms absent from the report can affect the rule-based parser and abstention check.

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

One struggle I would keep is making my own first attempt at a difficult question. For a comparison of two companies, I can open both reports, find the line items, and write down the dates and units before asking an agent. That takes a few extra minutes. It gives me an independent observation to bring into the conversation. Outside work, I would also keep the time spent listening to someone work through a decision. Being present while they hesitate is part of being a friend.

Tomorrow I can start small. For my next analysis I will record one assumption that matters, one piece of evidence that could overturn it, and one thing the available data cannot tell me. Then I will ask someone else which of those three they find least convincing. If agents eventually do most of the calculation, I still want curiosity, patience, and a willingness to correct myself to be habits people can count on.
