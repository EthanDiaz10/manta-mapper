from manta_mapper import bom


def test_totals_add_up():
    t = bom.totals()
    s = t["sections"]
    assert abs(t["test_only"] - sum(s[k] for k in bom.TEST_SECTIONS)) < 0.01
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


def test_budget_adds_shipping_and_tax_without_contingency():
    assert bom.CONTINGENCY == 0  # Ethan dropped the contingency, 2026-12-04
    t = bom.totals()
    for b in (t["budget_test"], t["budget_composite"]):
        base = b["parts_to_buy"] + b["shipping"] + b["tax"]
        assert abs(b["contingency"] - round(base * bom.CONTINGENCY, 2)) < 0.01
        assert abs(b["budget"] - (base + b["contingency"])) < 0.02
        assert b["shipping"] > 0 and b["tax"] > 0
    assert abs(t["budget_test"]["parts_to_buy"] - t["test_only_without_owned"]) < 0.01


def test_review_items_are_on_the_list():
    names = " ".join(i.item for i in bom.ITEMS)
    for word in ("SiK Telemetry", "Raspberry Pi 5", "Blenderm", "Ground control targets",
                 "tape measure", "Samsung 50S", "X2814 1100", "11x6"):
        assert word in names, word
    assert "Raspberry Pi 4" not in names and "Pi Zero 2 W" not in names  # Pi 5 only (Ethan, 2026-12-02)
    assert sum(1 for i in bom.ITEMS if i.section == "spares" and i.group == "Crash spar set") == 3
