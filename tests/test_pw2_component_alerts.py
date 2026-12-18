"""Powerwall 2 alert attribution, independent of the fan telemetry."""

from aiopytedapi.vitals import build_vitals


def _controller():
    part = "3012170-05-C"
    msa = []
    for package, module, alerts in (
        ("PACKAGE_A", "MODULE_A", ["THC_test_A", "PINV_test_A", "POD_test_A"]),
        ("PACKAGE_B", "MODULE_B", ["THC_test_B", "PINV_test_B", "POD_test_B"]),
    ):
        for serial, signal, alert in zip(
            (package, module, module), ("THC_AmbientTemp", "PINV_HeatsinkTemp", "POD_MinCellTemp"), alerts
        ):
            msa.append(
                {
                    "serialNumber": serial,
                    "signals": [{"name": signal, "value": 25}],
                    "activeAlerts": [{"name": alert}, {"name": alert}, {"name": None}, {}],
                }
            )
    return {
        "components": {"msa": msa},
        "esCan": {
            "bus": {
                "THC": [
                    {
                        "packageSerialNumber": "PACKAGE_A",
                        "packagePartNumber": part,
                        "alerts": {"active": ["THC_test_A"]},
                    },
                    {"packageSerialNumber": "PACKAGE_B", "packagePartNumber": part},
                ],
                "POD": [{"alerts": {"active": ["POD_bus_A"]}}, {}],
                "PINV": [{}, {}],
            },
        },
    }


def test_component_alerts():
    vitals = build_vitals(_controller(), {"vin": "GATEWAY"})
    for package, suffix in (("PACKAGE_A", "A"), ("PACKAGE_B", "B")):
        for kind, prefix in (("TETHC", "THC"), ("TEPINV", "PINV"), ("TEPOD", "POD")):
            block = vitals[f"{kind}--3012170-05-C--{package}"]
            expected = ["POD_bus_A"] if kind == "TEPOD" and suffix == "A" else []
            assert block["alerts"] == [*expected, f"{prefix}_test_{suffix}"]


def test_ambiguous_module_pairing():
    controller = _controller()
    controller["components"]["msa"].pop(1)
    vitals = build_vitals(controller, {"vin": "GATEWAY"})
    assert vitals["TETHC--3012170-05-C--PACKAGE_A"]["alerts"] == ["THC_test_A"]
    assert vitals["TEPINV--3012170-05-C--PACKAGE_A"]["alerts"] == []
    assert vitals["TEPOD--3012170-05-C--PACKAGE_A"]["alerts"] == ["POD_bus_A"]
    assert vitals["TEPINV--3012170-05-C--PACKAGE_B"]["alerts"] == []
    assert vitals["TEPOD--3012170-05-C--PACKAGE_B"]["alerts"] == []
