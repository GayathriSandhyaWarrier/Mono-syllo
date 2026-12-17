SM generator

Generates SM problems from S problems by swapping words using a lexicon.

Input: data/s_problems.json (S problems in pieces), data/lexicon.csv (word pairs)
Output: data/sm_problems.jsonl: 20 entailment (k = 1–4 swaps) + 20 non-entailment (one wrong-direction swap)

Run:
cd src
python generator.py

New S problems can be added to s_problems.json in the same format. Their terms should appear in lexicon.csv exactly as written.