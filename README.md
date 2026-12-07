# bilingual-directory-search

Search a local business directory in English, Traditional Chinese and Simplified Chinese, and route a customer's request to a few businesses that can actually take it.

This is a small reference build for a case study about a bilingual directory with a merchant CRM and an AI assistant. It runs on synthetic data: every business here is fictional, and nothing comes from a real client. Python standard library only, no API keys.

## What it shows

- **One comparable form for three scripts.** Text is width folded, lower cased and mapped from Traditional to Simplified before indexing and querying, so `國語牙醫`, `国语牙医` and `Mandarin speaking dentist` return the same businesses.
- **Concepts, not just keywords.** Categories, spoken languages and regions are listed once with the ways people write them in each script (`concepts.py`). When a query names one, it acts as a filter. Someone who asks for a Cantonese speaking dentist does not want Mandarin only dentists ranked lower; they want them left out. A specific category wins over its parent, so "immigration lawyer" does not return a contracts lawyer.
- **BM25 over CJK unigrams and bigrams plus English words**, with a small quality nudge from reputation.
- **Reputation from confirmed jobs only.** A Bayesian average of ratings on jobs both sides confirmed. Unconfirmed reviews are kept for moderation and never counted. One listing in the sample has twelve unconfirmed five star reviews to prove it.
- **Sponsored results are labelled and never boosted.** A test flips every sponsorship flag and checks that no score changes. In routing, at most one sponsored business is added as an extra slot, never in place of an organic match.
- **Lead routing with fairness rules.** Only businesses that are open, taking leads and under their daily cap get a request. Ties go to whoever has had fewer leads today. The same customer asking again within 24 hours gets the same routing back. A request with no recognisable category gets a clarifying question instead of a guess.

## Run it

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
pytest -q                                   # 21 tests
python eval/run_eval.py                     # retrieval eval: recall@3 and MRR
python -m dirsearch search "國語牙醫"
python -m dirsearch search "Cantonese dentist in Harbor East"
python -m dirsearch route "我需要一位講國語的牙醫" --when 2026-12-08T10:30
```

## Layout

```
src/dirsearch/script.py    script folding (Traditional to Simplified, width, case)
src/dirsearch/concepts.py  categories, languages and regions in three scripts
src/dirsearch/text.py      tokenizer: CJK unigrams and bigrams, English words
src/dirsearch/index.py     listing model, BM25 index, concept filters, reputation
src/dirsearch/routing.py   lead routing rules
data/make_listings.py      seeded generator for data/listings.json (fictional)
eval/queries.jsonl         24 queries across the three scripts with relevant ids
eval/run_eval.py           recall@3 and MRR
```

```mermaid
flowchart LR
  Q[Query in any script] --> N[Fold: width, case, Traditional to Simplified]
  N --> U[Understand: category, language, region]
  N --> T[Tokens: CJK bigrams, English words]
  U --> F[Filter listings]
  T --> B[BM25 score]
  F --> B
  B --> R[Rank, label sponsored]
  U --> RT[Router: open, accepting, under cap, reputation from confirmed jobs]
```

## Honest limits

- The eval set was written alongside the sample data, so a perfect score means the pipeline does what it was designed to do. It says nothing about real traffic. A real deployment needs queries sampled from real search logs, labelled by native speakers.
- The built-in Traditional to Simplified table covers the sample vocabulary and common service words only. Install the `opencc` extra (OpenCC, Apache 2.0) and it is used automatically. Some conversions are one to many in the other direction; this code only ever folds Traditional to Simplified, which is the safe direction for search.
- There is no vector search here. In the production design, Postgres full text search is paired with pgvector for meaning based matches. This repo keeps to the parts that can be shown and tested without a database.
- Opening hours ignore time zones and holidays.

## License

MIT. See LICENSE.
