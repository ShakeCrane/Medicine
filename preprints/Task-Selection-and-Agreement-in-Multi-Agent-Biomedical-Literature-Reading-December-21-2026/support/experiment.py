"""Family 001. Python 3.10+, standard library. Rates and differences in percent/points."""
import csv
import json
import math
import random
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

base = Path(__file__).resolve().parent
with (base / "dataset_tasks_anonymized.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
adj = [r for r in rows if r["state"] in {"passed", "rejected"}]
passed = [r for r in adj if r["state"] == "passed"]
kinds = ["claim", "recheck", "counter", "paper"]
if len(rows) != 10019 or len(adj) != 5284 or len(passed) != 2658:
    raise ValueError("Unexpected ledger version")


def count(rs, field):
    return dict(sorted(Counter(r[field] for r in rs).items()))


def rate(k, n):
    if not n:
        return None
    z = st.NormalDist().inv_cdf(.975)
    # Solve the score-test quadratic using counts.
    mid = (k + z*z/2)/(n + z*z)
    d = z * math.sqrt(k*(n-k)/n + z*z/4)/(n + z*z)
    return [k, n, round(100*k/n, 2), round(100*max(0, mid-d), 2), round(100*min(1, mid+d), 2)]


def subset(rs, k):
    return [r for r in rs if r["kind"] == k]


def accept(rs):
    return sum(r["state"] == "passed" for r in rs)


def contrast(a, b):
    # Naive pooled score comparison for reference only.
    x, n, y, m = len(subset(passed, a)), len(subset(adj, a)), len(subset(passed, b)), len(subset(adj, b))
    z = (x*m-y*n)*math.sqrt((n+m)/(n*m*(x+y)*(n+m-x-y)))
    return dict(pp=100*(x/n-y/m), z=z, p=math.erfc(abs(z)/math.sqrt(2)))


def cluster(a, b, key):
    # Resample the union, retaining each group's original row weights in a draw.
    cells = defaultdict(lambda: [0, 0, 0, 0])
    ids = [set(), set()]
    for r in adj:
        if r["kind"] not in (a, b) or not r[key]:
            continue
        j = int(r["kind"] == b)
        ids[j].add(r[key])
        v = cells[r[key]]
        v[2*j] += int(r["state"] == "passed")
        v[2*j+1] += 1
    common = ids[0] & ids[1]
    vals = [cells[i] for i in sorted(cells)]
    def diff(vs):
        x, n, y, m = map(sum, zip(*vs))
        return 100*(x/n-y/m) if n and m else None
    d = dict(groups=[len(s) for s in ids], shared=len(common), clusters=len(vals),
             pp=diff(vals), shared_pp=diff([cells[i] for i in common]) if common else None,
             shared_mean_pp=st.mean(diff([cells[i]]) for i in sorted(common)) if common else None)
    if key != "item_cluster":
        rng = random.Random(20261221)
        draws = [diff(rng.choices(vals, k=len(vals))) for _ in range(4000)]
        valid = sorted(x for x in draws if x is not None)
        d.update(valid=len(valid), percentile95=[valid[math.ceil(len(valid)*q)-1] for q in (.025,.975)])
    return d


def crossed(a, b):
    # Linearized ratio contrast, two-way cluster sandwich with G/(G-1) by component.
    groups = [[r for r in subset(adj,k) if r["source_cluster"] and r["worker"]] for k in (a,b)]
    scores = [defaultdict(float) for _ in range(3)]
    rates = [accept(g)/len(g) for g in groups]
    for sign, rs, p in zip((1,-1),groups,rates):
        for r in rs:
            w, d = r["worker"], r["source_cluster"]
            for block, key in zip(scores,(d,w,(d,w))):
                block[key] += sign*((r["state"]=="passed")-p)/len(rs)
    variances = [math.fsum(x*x for x in z.values())*len(z)/(len(z)-1) for z in scores]
    v = variances[0]+variances[1]-variances[2]
    if v <= 0:
        raise ValueError("Nonpositive two-way variance")
    diff = 100*(rates[0]-rates[1])
    se = 100*math.sqrt(v)
    return dict(n=list(map(len,groups)), cluster_counts=list(map(len,scores)), pp=round(diff,6),
                se=round(se,6), normal95=[round(diff+i*st.NormalDist().inv_cdf(.975)*se,4) for i in (-1,1)])


out = dict(states=count(rows, "state"), overall=rate(len(passed), len(adj)), by_kind={})
for k in kinds:
    all_k, a, p = (subset(rs, k) for rs in (rows, adj, passed))
    n, x, total = len(a), len(p), len(all_k)
    reasons = count([r for r in a if r["state"] == "rejected"], "verdict_reason")
    out["by_kind"][k] = dict(total=total, states=count(all_k, "state"),
        closed=count([r for r in all_k if r["state"] == "closed"], "verdict_reason"),
        rejected=reasons, rejection_pct_of_adj={j:round(100*v/n, 2) for j,v in reasons.items()},
        coverage=100*n/total, pass_stats=rate(x,n),
        extreme_pct=[100*x/total, 100*(x+total-n)/total],
        sources=len(set(r["source_cluster"] for r in a if r["source_cluster"])),
        missing_source=sum(not r["source_cluster"] for r in a),
        positive_span_rows=sum(int(r["n_spans"]) > 0 for r in p),
        matched=sum(int(r["matched_spans"]) for r in p),
        finding=count(p,"finding"), stated=count(p,"stated"),
        not_stated=rate(count(p,"stated").get("not_stated",0),x) if k in kinds[:2] else None)
for a,b in [("claim","recheck"), ("counter","claim")]:
    out[a+"_minus_"+b] = {"iid": contrast(a,b), "two_way": crossed(a,b), **{key:cluster(a,b,key) for key in
        (["source_cluster","worker","item_cluster"] if a=="claim" else ["source_cluster","worker"])}}
for key in ("relation","stated","disease","entity"):
    c = Counter(r[key] for r in passed if r[key])
    out[key] = dict(n=c.total(), unique=len(c), counts={k:[v,round(v*100/c.total(),2)]
        for k,v in sorted(c.items(),key=lambda kv:(-kv[1],kv[0])) if key in ("relation","stated") or v>=5})
if any((r["stated"]=="stated") != bool(r["relation"]) or r["n_spans"]!=r["matched_spans"] for r in passed):
    raise ValueError("Inconsistent tags or span audit")
workers = count(adj,"worker")
if "" in workers:
    raise ValueError("Missing worker")
active = {}
rates = []
for w,n in workers.items():
    if n < 50:
        continue
    rs = [r for r in adj if r["worker"] == w]
    rates.append(100*accept(rs)/n)
    active[w] = dict(n=n, passes=accept(rs), pct=round(rates[-1],2), mix=count(rs,"kind"),
        reasons=count(rs,"verdict_reason"), outlier_pct=round(100*count(rs,"verdict_reason").get("outlier",0)/n,2))
out["workers"] = dict(total=len(workers), active=len(active), mean=st.mean(rates), sd=st.pstdev(rates),
                      low=min(rates), high=max(rates), details=active)
out["coverage_pct"] = 100*len(adj)/len(rows)
out["spans"] = dict(total=sum(int(r["n_spans"]) for r in passed),
    with_spans=sum(int(r["n_spans"])>0 for r in passed),
    without_spans=sum(int(r["n_spans"])==0 for r in passed),
    matched=sum(int(r["matched_spans"]) for r in passed),
    with_names=sum(bool(r["entity"] and r["disease"]) for r in passed))
out["extreme_gap_pp"] = out["by_kind"]["claim"]["extreme_pct"][0]-out["by_kind"]["recheck"]["extreme_pct"][1]
# Exact overlap is a content match, without a verified parent-child link.
items = defaultdict(dict)
for r in adj:
    if r["item_cluster"]:
        group = items[r["item_cluster"]]
        if r["kind"] in group:
            raise ValueError("Nonunique item within a kind")
        group[r["kind"]] = [r["state"], r["verdict_reason"]]
out["matched_items"] = [items[i] for i in sorted(items) if len(items[i]) == 2]
out["span_coverage"] = dict(sorted(Counter(
    (r["stated"] or r["finding"]) + ("/quoted" if int(r["n_spans"]) else "/no-quote")
    for r in passed).items()))
summary = json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False)
(base / "audit_summary.json").write_text(summary+"\n", encoding="utf-8")
for k,v in out.items():
    print(k, {i:j for i,j in v.items() if i!="details" and (i!="counts" or k in ["relation","stated"])} if isinstance(v,dict) else v)
