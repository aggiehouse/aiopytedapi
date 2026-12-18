"""Verify the PW2 raw fan signals are requested and associated by package serial."""

from aiopytedapi.queries import PW2_THC_FAN_SIGNAL_NAMES, QueryRole, get_query
from aiopytedapi.vitals import build_vitals


def test_raw_fans():
    part = "3012170-05-C"
    names = PW2_THC_FAN_SIGNAL_NAMES
    assert len(names) == 5
    for name in names:
        assert name in get_query(QueryRole.DEVICE_CONTROLLER_FULL).variables
    controller = {
        "components": {
            "msa": [
                {"serialNumber": "B", "signals": [{"name": name, "value": idx + 1} for idx, name in enumerate(names)]},
                {"serialNumber": "A", "signals": [{"name": names[0], "value": 0}, {"name": names[1]}]},
            ],
        },
        "esCan": {
            "bus": {"THC": [{"packageSerialNumber": serial, "packagePartNumber": part} for serial in ("A", "B", "C")]},
        },
    }
    vitals = build_vitals(controller, {"vin": "GATEWAY"})
    a, b, c = (vitals[f"TETHC--{part}--{serial}"] for serial in ("A", "B", "C"))
    assert a[names[0]] == 0
    assert a[names[1]] is None
    assert names[2] not in a
    assert [b[n] for n in names] == [1, 2, 3, 4, 5]
    assert all(n not in c for n in names)
