"""Evaluate cumulative retrieval variants on the public data, with the fixed generator."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv
from bs4 import BeautifulSoup
from langchain_text_splitters import RecursiveCharacterTextSplitter
from rank_bm25 import BM25Okapi
import hw4 as h


def evaluate(folder=Path("public_test")):
    corpus = h.load_corpus(folder / "corpus")
    questions = h.load_json(folder / "questions.json")
    gold = h.load_json(folder / "ground_truth.json")
    splitter = RecursiveCharacterTextSplitter()
    rows = []
    answers = {}
    for stage in range(8):
        chunks = []
        for name, html in sorted(corpus.items()):
            if stage >= 2:
                chunks.extend(h.chunk_document(name, html))
                continue
            soup = BeautifulSoup(html, "html.parser")
            meta = h.metadata(name, soup)
            if stage:
                for table in soup.select("table"):
                    table.replace_with(h.table_to_text(str(table)))
            chunks.extend(splitter.create_documents([soup.get_text()], metadatas=[meta]))
        tokenize = h.tokens if stage >= 3 else lambda s: s.lower().split()
        index = chunks, BM25Okapi([tokenize(c.page_content) for c in chunks])
        jobs = {}
        keys = {}
        for qid, question in questions.items():
            if stage >= 4:
                found = h.ranked(index, question, abstain=stage == 7, boost_rows=stage >= 6, balance=stage >= 5)
            else:
                scores = index[1].get_scores(tokenize(question))
                found = [chunks[i] for i in sorted(range(len(scores)), key=scores.__getitem__, reverse=True)[:5]]
            key = (question, h.format_context(found))
            keys[qid] = key
            if key not in answers:
                jobs[key] = found
            item = gold[qid]
            rows.append(dict(stage=stage, id=qid, answerable=bool(item["evidence"]), kept=bool(found),
                             hit=h.retrieval_hit(found, item) if item["evidence"] else False))
        batch = [r for r in rows if r["stage"] == stage]
        with ThreadPoolExecutor(max_workers=8) as pool:
            responses = pool.map(lambda key: h.generate(key[0], jobs[key]), jobs)
            answers.update(zip(jobs, responses))
        for row in batch:
            row["answer"] = answers[keys[row["id"]]]
            row["correct"] = h.answer_correct(row["answer"], gold[row["id"]])
        print(stage, sum(r["correct"] for r in batch), sum(r["hit"] for r in batch), sum(r["kept"] and r["answerable"] for r in batch),
              sum(not r["kept"] and not r["answerable"] for r in batch))
    with open("ablation_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    evaluate()
