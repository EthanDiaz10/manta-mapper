from manta_mapper import bom


def test_totals_add_up():
    t = bom.totals()
    s = t["sections"]
    assert abs(t["test_only"] - (s["shared"] + s["tools"] + s["epp"])) < 0.01
    assert abs(t["test_then_composite"] - sum(s.values())) < 0.01
    assert abs(t["test_then_composite"] - t["test_then_composite_without_owned"] - t["owned_value"]) < 0.01
    assert abs(t["checked_value"] + t["estimate_value"] - t["test_then_composite"]) < 0.01


def test_every_item_is_sectioned_and_marked():
    for i in bom.ITEMS:
        assert i.section in bom.SECTIONS
        assert i.price in (bom.C1128, bom.C1201, bom.C1202, bom.EST)
        assert i.owned in ("", "owned", "borrowed")
    # the aramid belly ply is baseline now (2026-12-02)
    assert any("Kevlar 285" in i.item and i.section == "composite" for i in bom.ITEMS)


def test_bought_sizes_cover_the_current_baseline():
    c = bom.sizing_check()
    assert c["tip_tube_ok"] and c["root_tubes_ok"] and c["epp_ok"] and c["glass_ok"]
