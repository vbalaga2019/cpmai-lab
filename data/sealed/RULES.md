# Rules for opening the sealed final test batch

Written on 2026-12-12, before the batch was opened. Synthetic data only.

**Why this batch exists.** The batch in `data/new_batch/` was meant to give one final score. After it did, the rules were fixed against it (the no-PO rule, commit `a17c4c0`), and scripts 13, 14, 19 and 20 reused it. It is now a development batch. This batch is the final test.

**The claim being tested.** On Week 1 conditions (realism dial at 0), classifier v0.1 adds nothing over the match rules, so the decision is "rules only".

**The rules**

1. **Seal first, open later.** The batch, this file and the manifest are committed to git before `22_open_sealed_batch.py` is run. The commit date proves the rules came first.
2. **The contenders are frozen.** The match rules (`notebooks/ap_match.py`) and classifier v0.1 (`models/classifier_v0.1.joblib`) are scored exactly as fingerprinted in `manifest.json`. If either changes, the script refuses to run: a changed contender needs a new sealed batch.
3. **The decision rule is fixed now.** The classifier replaces the rules only if it misses fewer real exceptions **and** holds no more clean bills. Otherwise the rules stay. This needs no weighting of one mistake against the other. [Judgment, to be confirmed by the Finance Controller]
4. **Opened once.** The script records the result in `opened.json` and refuses to run again.
5. **No second chances.** Nothing changed after opening may be scored on this batch and called final. Any later use is logged as development use, and a new final test needs a new sealed batch.
6. **Questions before answers.** Both contenders flag every invoice before the answer key is read.
