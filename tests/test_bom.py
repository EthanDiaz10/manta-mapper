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
        assert i.price in (bom.C1128, bom.C1201, bom.C1202, bom.C1208, bom.C1214, bom.EST)
        assert i.owned in ("", "owned", "borrowed", "bought")
    # the aramid belly ply is baseline now (2026-12-02)
    assert any("Kevlar 285" in i.item and i.section == "composite" for i in bom.ITEMS)


def test_bought_sizes_cover_the_current_baseline():
    c = bom.sizing_check()
    assert c["tip_tube_ok"] and c["root_tubes_ok"] and c["epp_ok"] and c["glass_ok"]


def test_budget_adds_shipping_tax_and_contingency():
    assert bom.CONTINGENCY == 0  # Ethan removed it for now, 2026-12-08
    t = bom.totals()
    for b in (t["budget_test"], t["budget_composite"]):
        base = b["parts_to_buy"] + b["shipping"] + b["tax"]
        assert abs(b["contingency"] - round(base * bom.CONTINGENCY, 2)) < 0.01
        assert abs(b["budget"] - (base + b["contingency"])) < 0.02
        assert b["shipping"] > 0 and b["tax"] > 0
    assert abs(t["budget_test"]["parts_to_buy"] - t["test_only_without_owned"]) < 0.01


def test_review_items_are_on_the_list():
    names = " ".join(i.item for i in bom.ITEMS)
    for word in ("SiK Telemetry", "Raspberry Pi 4", "Blenderm", "Molicel P45B", "X2820 920", "11x7", "80A",
                 "KR260", "hi-start", "14x12 x 1000", "16x14"):
        assert word in names, word
    for gone in ("Raspberry Pi 5", "X2814", "10x7", "4S1P", "Samsung 50S"):  # v5 propulsion/camera replaced (rev 7)
        assert gone not in names, gone
    assert sum(1 for i in bom.ITEMS if i.section == "spares" and i.group == "Crash spar set") == 3


def test_v6_panels_fit_two_14in_epp_sheets():
    c = bom.sizing_check()
    assert abs(c["span_m"] - 2.00) < 1e-9
    assert not c["epp_nest_fits"] and c["epp_sheets"] == 2 and c["epp_ok"]
    assert c["epp_one_panel_m"][1] < 14 * 0.0254 - 0.03
    assert c["tip_tube_ok"] and c["root_tubes_ok"]


def test_v5_sizing_still_reproducible():
    c = bom.sizing_check(x=bom.V5_X)
    assert abs(c["span_m"] - 1.80) < 1e-9 and c["tip_tube_ok"]


def test_survey_gear_is_out_of_the_totals():
    assert "survey" not in bom.SECTIONS  # Ethan dropped it, 2026-12-08
    assert not any("Ground control targets" in i.item for i in bom.ITEMS)
    assert any("Ground control targets" in i.item for i in bom.OPTIONAL_SURVEY)


def test_professor_purchases_leave_the_to_buy_totals():
    t = bom.totals()
    assert t["bought_value"] > 300
    bought = [i for i in bom.ITEMS if i.owned == "bought"]
    assert any("Pocket ELRS" in i.item for i in bought)
    assert any("KR260" in i.item for i in bought)  # her AMD kit flies in v6
    assert any("5 V 3 A UBEC" in i.item for i in bought)  # her UBEC powers the Pi 4
    assert not any("Skywalker 40A" in i.item for i in bom.ITEMS)  # too small for the X2820 (rev 7)
    # part-bought lines are split: the PVA release is still to buy, the wax is bought
    assert any(i.item.startswith("PVA #10") and not i.owned for i in bom.ITEMS)
    assert any(i.item.startswith("Partall #2") and i.owned == "bought" for i in bom.ITEMS)
    assert {n.split(",")[0] for n, _, _ in bom.BOUGHT_NOT_USED} >= {"SunnySky X2216 V3 1100 KV", "Hobbywing Skywalker 40A V2 ESC (3-4S)"}
