"""qsec-tco: QKD vs PQC total cost of ownership for your links."""
import argparse, json, sys
from .model import compare


def main(argv=None):
    ap = argparse.ArgumentParser(prog="qsec-tco", description=__doc__)
    ap.add_argument("scenario", help="scenario JSON (links, qkd and pqc cost inputs)")
    ap.add_argument("--years", type=int)
    ap.add_argument("--discount", type=float)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        sc = json.load(open(a.scenario))
        if a.years: sc["years"] = a.years
        if a.discount is not None: sc["discount_rate"] = a.discount
        r = compare(sc)
    except (OSError, KeyError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr); return 2
    if a.json:
        print(json.dumps(r, indent=2)); return 0
    cur = sc.get("currency", "")
    print(f"NPV over {r['years']} years at {r['discount_rate']:.0%} ({cur})")
    print(f"{'link':<18}{'km':>6}{'nodes':>6}{'QKD kbps':>10}{'QKD':>14}{'PQC':>12}{'QKD+PQC':>14}")
    for x in r["links"]:
        flag = "" if x["qkd_meets_rate"] else " *"
        print(f"{x['link']:<18}{x['km']:>6}{x['trusted_nodes']:>6}{x['qkd_key_bps'] / 1e3:>10.2f}{x['npv_qkd']:>14,.0f}"
              f"{x['npv_pqc']:>12,.0f}{x['npv_qkd_plus_pqc']:>14,.0f}{flag}")
    t = r["total"]
    print(f"{'total':<18}{'':>6}{t['trusted_nodes']:>6}{'':>10}{t['npv_qkd']:>14,.0f}{t['npv_pqc']:>12,.0f}{t['npv_qkd_plus_pqc']:>14,.0f}")
    if t["links_failing_rate"]:
        print("* QKD key rate below requirement on: " + ", ".join(t["links_failing_rate"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
