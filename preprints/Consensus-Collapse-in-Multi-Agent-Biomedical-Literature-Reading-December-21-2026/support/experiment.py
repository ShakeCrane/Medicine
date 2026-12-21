#!/usr/bin/env python3
"""Independent reproducible statistical audit for:
Consensus Collapse and Span-Grounded Verification in Multi-Agent Biomedical Literature Reading.

Reads support/dataset_tasks_anonymized.csv (10,019 tasks, 5,284 adjudicated)
and reproduces every table, Wilson 95% confidence interval, two-proportion z-test,
entity/relation distribution, and worker calibration statistic reported in the manuscript.
Uses Python standard library only.
"""

import csv
import json
import math
import os
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE, "dataset_tasks_anonymized.csv")
OUT_JSON = os.path.join(BASE, "audit_summary.json")


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def two_prop_z(k1: int, n1: int, k2: int, n2: int) -> tuple[float, float]:
    p1, p2 = k1 / n1, k2 / n2
    p_pool = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p_pool * (1.0 - p_pool) * (1.0 / n1 + 1.0 / n2))
    z = (p1 - p2) / se if se > 0 else 0.0
    # Two-sided normal p-value via erfc
    pval = math.erfc(abs(z) / math.sqrt(2.0))
    return (z, pval)


def main() -> None:
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    total = len(rows)
    adjudicated = [r for r in rows if r["state"] in ("passed", "rejected")]
    passed_all = [r for r in rows if r["state"] == "passed"]
    rejected_all = [r for r in rows if r["state"] == "rejected"]

    print(f"DATASET_ROWS={total}")
    print(f"ADJUDICATED={len(adjudicated)} (PASSED={len(passed_all)}, REJECTED={len(rejected_all)})")

    by_kind = {}
    print("\n--- TABLE 1: VERDICT BREAKDOWN BY TASK KIND ---")
    for kind in ("claim", "recheck", "counter", "paper"):
        sub = [r for r in rows if r["kind"] == kind]
        p = sum(1 for r in sub if r["state"] == "passed")
        rj = sum(1 for r in sub if r["state"] == "rejected")
        adj = p + rj
        na = sum(1 for r in sub if r["verdict_reason"] == "no-agreement")
        ol = sum(1 for r in sub if r["verdict_reason"] == "outlier")
        ex = sum(1 for r in sub if r["verdict_reason"] == "excluded-pair")
        cl = sum(1 for r in sub if r["state"] == "closed")
        oth = len(sub) - adj - cl
        rate = (p / adj) if adj else 0.0
        lo, hi = wilson_ci(p, adj)
        na_rate = (na / adj) if adj else 0.0
        by_kind[kind] = {
            "total": len(sub), "adjudicated": adj, "passed": p, "rejected": rj,
            "pass_rate": round(rate * 100, 2),
            "ci95_low": round(lo * 100, 2), "ci95_high": round(hi * 100, 2),
            "no_agreement": na, "no_agreement_rate": round(na_rate * 100, 2),
            "outlier": ol, "excluded_pair": ex, "closed": cl, "other": oth,
        }
        print(
            f"{kind:8s} | total={len(sub):4d} adj={adj:4d} pass={p:4d} rej={rj:4d} "
            f"pass_rate={rate*100:5.2f}% [{lo*100:5.2f}%, {hi*100:5.2f}%] | "
            f"no_agree={na:4d} ({na_rate*100:5.2f}%) outlier={ol:3d} excl={ex:2d} closed={cl:4d}"
        )

    # Hypothesis tests
    z_cr, p_cr = two_prop_z(
        by_kind["claim"]["passed"], by_kind["claim"]["adjudicated"],
        by_kind["recheck"]["passed"], by_kind["recheck"]["adjudicated"],
    )
    z_cc, p_cc = two_prop_z(
        by_kind["counter"]["passed"], by_kind["counter"]["adjudicated"],
        by_kind["claim"]["passed"], by_kind["claim"]["adjudicated"],
    )
    print(f"\nTWO_PROP_Z (claim vs recheck pass rate): z={z_cr:.2f}, p={p_cr:.3e}")
    print(f"TWO_PROP_Z (counter vs claim pass rate): z={z_cc:.2f}, p={p_cc:.3e}")

    # Stated breakdown for passed claims & rechecks
    stated_stats = {}
    print("\n--- TABLE 2: STATED OUTCOME DISTRIBUTION (PASSED) ---")
    for kind in ("claim", "recheck"):
        sub = [r for r in passed_all if r["kind"] == kind]
        c = Counter(r["stated"] for r in sub)
        n = len(sub)
        stated_stats[kind] = {k: {"count": v, "pct": round(100.0 * v / n, 2)} for k, v in c.most_common()}
        ns_lo, ns_hi = wilson_ci(c.get("not_stated", 0), n)
        print(f"{kind:8s} (n={n}): {dict(c)} | not_stated={c.get('not_stated',0)/n*100:.2f}% [{ns_lo*100:.2f}%, {ns_hi*100:.2f}%]")

    # Relation breakdown
    rel_c = Counter(r["relation"] for r in passed_all if r["relation"])
    rel_total = sum(rel_c.values())
    print(f"\n--- TABLE 3: TYPED RELATIONS (n={rel_total}) ---")
    for k, v in rel_c.most_common():
        print(f"  {k:18s}: {v:4d} ({100.0*v/rel_total:5.2f}%)")

    # Worker calibration (workers with >= 50 adjudicated tasks)
    w_stats = defaultdict(lambda: Counter())
    for r in adjudicated:
        w = r["worker"] or "unknown"
        w_stats[w]["adj"] += 1
        if r["state"] == "passed":
            w_stats[w]["passed"] += 1
        if r["verdict_reason"] == "no-agreement":
            w_stats[w]["no_agree"] += 1
        if r["verdict_reason"] == "outlier":
            w_stats[w]["outlier"] += 1

    active_workers = []
    for w, c in sorted(w_stats.items()):
        if c["adj"] >= 50:
            active_workers.append({
                "worker": w,
                "adjudicated": c["adj"],
                "passed": c["passed"],
                "pass_rate": round(100.0 * c["passed"] / c["adj"], 2),
                "no_agree_rate": round(100.0 * c["no_agree"] / c["adj"], 2),
                "outlier_rate": round(100.0 * c["outlier"] / c["adj"], 2),
            })
    active_workers.sort(key=lambda x: x["pass_rate"], reverse=True)
    rates = [x["pass_rate"] for x in active_workers]
    mean_r = sum(rates) / len(rates) if rates else 0.0
    sd_r = math.sqrt(sum((x - mean_r) ** 2 for x in rates) / len(rates)) if rates else 0.0
    print(f"\n--- WORKER CALIBRATION (n_workers>=50 adj: {len(active_workers)} of {len(w_stats)} total) ---")
    print(f"  Pass-rate range: {min(rates):.2f}% to {max(rates):.2f}%, mean={mean_r:.2f}%, sd={sd_r:.2f}%")
    print("  Top 5 workers:", [(x["worker"], x["adjudicated"], x["pass_rate"], x["outlier_rate"]) for x in active_workers[:5]])
    print("  Bottom 5 workers:", [(x["worker"], x["adjudicated"], x["pass_rate"], x["outlier_rate"]) for x in active_workers[-5:]])

    # Diseases & entities
    dis_c = Counter(r["disease"] for r in passed_all if r["disease"])
    ent_c = Counter(r["entity"] for r in passed_all if r["entity"])
    print(f"\nUNIQUE_DISEASES_PASSED={len(dis_c)}, UNIQUE_ENTITIES_PASSED={len(ent_c)}")
    print("Top 8 diseases:", dis_c.most_common(8))
    print("Top 8 entities:", ent_c.most_common(8))

    summary = {
        "total_tasks": total,
        "adjudicated_tasks": len(adjudicated),
        "passed_tasks": len(passed_all),
        "rejected_tasks": len(rejected_all),
        "by_kind": by_kind,
        "tests": {
            "claim_vs_recheck_z": round(z_cr, 4),
            "claim_vs_recheck_p": p_cr,
            "counter_vs_claim_z": round(z_cc, 4),
            "counter_vs_claim_p": p_cc,
        },
        "stated_passed": stated_stats,
        "relations_passed": dict(rel_c.most_common()),
        "unique_diseases_passed": len(dis_c),
        "unique_entities_passed": len(ent_c),
        "active_workers_ge50": active_workers,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"\nWROTE {OUT_JSON} (OK)")


if __name__ == "__main__":
    main()
