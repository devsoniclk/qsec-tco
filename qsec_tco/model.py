"""Total cost of ownership: QKD, PQC, or QKD with PQC authentication.

Every price is an input you supply. The model adds the structural costs that
vendor quotes tend to leave out:

* QKD links longer than the maximum span need trusted nodes, and each trusted
  node is a secured site holding keys in the clear (ETSI GR QKD 007; NCSC and
  NSA position papers).
* QKD still needs classical authentication of the public channel, so the QKD
  option always carries an authentication cost (PQC signatures or pre-shared
  keys).
* QKD needs dedicated or multiplexed fibre; PQC rides existing links.
* Both options carry engineering and re-migration (crypto agility) costs.

The key rate check uses a simple exponential loss model: rate(L) =
rate_at_0 * 10^(-(alpha*L + extra_db)/10), cut off at max_span_km.
"""
import math


def npv(flows, rate):
    """flows[y] = cash outflow in year y (y=0 is today)."""
    return sum(f / (1 + rate) ** y for y, f in enumerate(flows))


def _span_plan(dist, max_span):
    spans = max(1, math.ceil(dist / max_span))
    return spans, spans - 1, dist / spans


def key_rate(span_km, q):
    if span_km > q["max_span_km"]:
        return 0.0
    loss_db = q["fiber_db_per_km"] * span_km + q.get("extra_loss_db", 0)
    return q["rate_at_0km_bps"] * 10 ** (-loss_db / 10)


def qkd_link_cost(link, q, years):
    spans, nodes, span_km = _span_plan(link["km"], q["max_span_km"])
    rate = key_rate(span_km, q)
    need = link.get("key_bps", 0)
    flows = [0.0] * (years + 1)
    capex = spans * q["device_pair_capex"] + nodes * q["trusted_node_capex"]
    flows[0] += capex + q.get("integration_capex", 0)
    for y in range(1, years + 1):
        flows[y] += capex * q.get("maintenance_pct", 0.1)
        flows[y] += link["km"] * q.get("fiber_per_km_year", 0) if not link.get("fiber_owned") else 0
        flows[y] += nodes * q.get("trusted_node_opex_year", 0)
        flows[y] += (spans * 2 + nodes) * q.get("power_kw_per_device", 0) * 8760 * q.get("power_price_kwh", 0)
        flows[y] += q.get("auth_cost_year", 0)                  # classical authentication is still required
        if q.get("replace_years") and y % q["replace_years"] == 0 and y < years:
            flows[y] += spans * q["device_pair_capex"]
    return {"spans": spans, "trusted_nodes": nodes, "span_km": round(span_km, 1), "key_bps": rate,
            "meets_key_rate": rate >= need, "flows": flows}


def pqc_link_cost(link, p, years):
    flows = [0.0] * (years + 1)
    flows[0] += 2 * p.get("endpoint_capex", 0) + p.get("engineering_hours", 0) * p.get("hour_rate", 0)
    for y in range(1, years + 1):
        flows[y] += 2 * p.get("endpoint_license_year", 0)
        if p.get("remigrate_years") and y % p["remigrate_years"] == 0:
            flows[y] += p.get("remigrate_hours", 0) * p.get("hour_rate", 0)
    return {"flows": flows}


def compare(scenario):
    years, rate = scenario.get("years", 10), scenario.get("discount_rate", 0.08)
    q, p = scenario["qkd"], scenario["pqc"]
    rows = []
    for link in scenario["links"]:
        qk = qkd_link_cost(link, q, years)
        pc = pqc_link_cost(link, p, years)
        both = [a + b for a, b in zip(qk["flows"], pc["flows"])]
        rows.append({"link": link["name"], "km": link["km"], "trusted_nodes": qk["trusted_nodes"],
                     "qkd_key_bps": qk["key_bps"], "qkd_meets_rate": qk["meets_key_rate"],
                     "npv_qkd": npv(qk["flows"], rate), "npv_pqc": npv(pc["flows"], rate),
                     "npv_qkd_plus_pqc": npv(both, rate)})
    tot = {k: sum(r[k] for r in rows) for k in ("npv_qkd", "npv_pqc", "npv_qkd_plus_pqc")}
    tot["trusted_nodes"] = sum(r["trusted_nodes"] for r in rows)
    tot["links_failing_rate"] = [r["link"] for r in rows if not r["qkd_meets_rate"]]
    return {"years": years, "discount_rate": rate, "links": rows, "total": tot}
