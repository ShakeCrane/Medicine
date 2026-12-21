# Verification boundary for Family 001

## Population and provenance

The starting point was the ledger in commit 4688cb6. Unique task prefixes were matched to local records and checked for kind and state. None of the 10,019 verdicts or intermediate states was recoded. The earlier source-prefix column was empty for the decided claims and rechecks. It cannot support a paper bootstrap.

For each of 5,283 available decision packages, the local source bytes matched the SHA-256 digest in the payload. One rejected recheck had no package. One previously blank rejected claim answer was recovered. Each pass had a nonempty receipt field. Receipt authenticity was not independently verified.

The release retains kind, state and reason. Worker codes distinguish execution identities. Shuffled source codes group equal byte strings. For claims and rechecks, shuffled item codes group equal ordered triples of source digest, subject and object. The codes are local to this version. Different excerpts of a publication can form different groups. Worker labels, row order, prefixes, source digests, dates, quotes, receipts and raw responses from the private ledger are withheld or replaced. The public history and rare combinations can still permit linkage. A field and pattern scan found no obvious credentials, contact details or passages of article text. It cannot certify anonymity.

## Reproduction from the public CSV

Run `python3 support/experiment.py` with Python 3.10+ from the manuscript directory. Compare stdout with `experiment.log` and the regenerated `audit_summary.json` with the archived copy. The JSON includes all worker profiles with at least 50 decisions. Percentages use unrounded counts. A pass vector lists successes, decisions, percent and the lower and upper Wilson endpoints. The two pooled z tests and Wilson intervals assume independent rows. They serve as reference calculations only.

For each contrast use the union of source clusters or workers. Sample the same number of clusters with replacement, carry along all their rows, and compute the pooled difference. Each analysis resets seed 20261221 and selects nearest-rank percentiles of 4,000 draws. The crossed estimate adds source and worker sandwich variances and subtracts the joint-cell variance, with G/(G−1) applied separately. The first contrast uses 4,938 complete rows for source and crossed estimates and 4,939 for worker estimates. The overlap analysis reports both pooled rates differenced and the equal-weight mean of within-cluster differences. Extreme assignments concern every undecided row, including 4,656 closed tasks. Some closures may never have a well-defined outcome.

## What remains private or unmeasured

For passes only, the private check compared each UTF-8 quote to the source bytes at zero-based half-open offsets, subject to bounds. All 2,555 supplied spans matched. Only 1,541 passes supplied spans. The CSV allows a recount from recorded match counts. Rechecking byte equality would require private source material. A match establishes no entailment. Entity and disease counts use available legacy strings on 1,122 passes, without concept normalization. Neither calibration against truth nor clinical safety, diagnosis or efficacy can be evaluated here.
