from qsec_tco.model import pqc_link_cost


def test_year_zero_carries_the_endpoint_capex_and_the_engineering_hours():
    params = {"endpoint_capex": 5000, "engineering_hours": 40, "hour_rate": 150,
              "endpoint_license_year": 800}
    flows = pqc_link_cost({"name": "a", "km": 100}, params, 5)["flows"]
    assert len(flows) == 6
    assert flows[0] == 2 * 5000 + 40 * 150
    assert all(flow == 2 * 800 for flow in flows[1:])


def test_remigration_lands_on_its_interval_and_nowhere_else():
    params = {"endpoint_license_year": 100, "remigrate_years": 3,
              "remigrate_hours": 10, "hour_rate": 100}
    flows = pqc_link_cost({}, params, 6)["flows"]
    assert flows[1] == 200 and flows[2] == 200
    assert flows[3] == 200 + 10 * 100
    assert flows[6] == 200 + 10 * 100
