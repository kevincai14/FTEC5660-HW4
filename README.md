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

Ten years from now I expect I will be able to ask an agent for any company's net accounts receivable in any year and have an answer before I finish the sentence. What I do not expect it to remove is the moment before I use that number. A figure can be perfectly formatted, correctly copied, and still be the wrong figure: the prior-year column, a segment instead of the group, a definition that changed in the notes. In this homework, I found a passage that mentioned both revenue and customers. The harder part was recognizing that it never said how much the largest customer contributed. In a world where every number arrives with a confident paragraph attached to it, the scarcer person is the one who stops and says: this is plausible, and I am not convinced yet. That is the person I want to be, and I want to be able to answer “what would make you change your mind?” with something specific rather than with a feeling.

### Putting my name on a forecast

The ambition that survives is narrower than a career in finance. It is the seat where an incomplete forecast meets a decision that somebody has to pay for. If a number affects whether a business gets financed, then someone should be able to say which assumption the number rests on, whether that assumption was tested, and who carries the loss if it fails. Agents will make the arithmetic cheap, and they will make the alternative scenarios cheap along with it. What they will not make cheap is the willingness to be the person whose name is on the assumption.

Two struggles I would keep, even though an agent could finish both faster. The first is writing down the date, the unit and the definition before I look at the answer: not because I distrust the machine, but because I cannot audit a number I have never held myself. That costs minutes. The second costs more than minutes. It is going back to say that a conclusion I defended is wrong. The price is not arithmetic; it is the small public cost of being the person who changes their mind, and only a person who is present can pay it. I would also keep the habit of letting the most junior person in the room finish an objection before I restate my conclusion, because the objection that is easiest to interrupt is often the one worth hearing.

### What my “I checked” should mean

The abilities I expect to remain valuable are not the ones that read well on a list. Knowing why a definition was set the way it was — this consolidation, this period, this adjustment — is knowledge an agent reproduces only after somebody has written it down, and somebody still has to judge whether the old reason still holds. Being correctable is a skill as well. It is the one I would most want to be judged on, and the hardest to demonstrate, because it only shows up on the day I am wrong.

If my value is no longer measured by how much I produce, I would rather it be measured by whether my “I checked” is worth something. That sounds modest, but it is testable: people either trust the check or they redo it. I hope a friend who has never seen my work would say that I listen long enough for them to work out what they think.

Tomorrow I will start with the next analysis I touch. Before I ask any agent, I will write down one assumption the conclusion depends on, one piece of evidence that would overturn it, and one thing the data cannot tell me. Then I will hand those three lines to someone else and ask which of them is the weakest. Whatever the calculation does afterwards, that page will be mine, and it will be the part I am willing to be wrong about in public.
