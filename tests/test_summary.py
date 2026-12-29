from copy import deepcopy

from change_orders import build_change_order, summary


def test_summary_lists_changes_in_order_without_internal_fields():
    boq = [{"id": "a", "name": "Wardrobe", "room": "Bedroom", "qty": 40, "rate": 1500},
           {"id": "b", "name": "Light", "qty": 20, "rate": 800}]
    co = build_change_order(boq, [
        {"action": "add", "name": "Desk", "room": "Study", "qty": 1, "rate": 1234567.50, "cost_rate": 900},
        {"action": "remove", "line_id": "b"},
        {"action": "qty", "line_id": "a", "qty": 38.5},
    ], number="CO-02", title="Room changes", days=3)
    before = deepcopy(co)
    assert summary(co) == (
        "CO-02: Room changes\n"
        "- Added: Desk (Study), qty 1: +₹12,34,567.50\n"
        "- Removed: Light, qty 20: -₹16,000.00\n"
        "- Changed: Wardrobe (Bedroom), qty 40 to 38.5: -₹2,250.00\n"
        "Total difference: +₹12,16,317.50\n"
        "Extra days: 3"
    )
    assert co == before


def test_summary_shows_credit_and_zero_days():
    co = build_change_order([{"id": "a", "name": "Shelf", "qty": 1, "rate": 99.25}],
                            [{"action": "remove", "line_id": "a"}], number="CO-03", title="Drop shelf")
    assert summary(co).endswith("Total difference: -₹99.25\nExtra days: 0")


def test_summary_balanced_changes():
    co = build_change_order([{"id": "a", "name": "Chair", "qty": 2, "rate": 1500},
                             {"id": "b", "name": "Bench", "qty": 1, "rate": 2000}],
                            [{"action": "qty", "line_id": "a", "qty": 3},
                             {"action": "add", "name": "Lamp", "room": "Hall", "qty": 1, "rate": 500},
                             {"action": "remove", "line_id": "b"}],
                            number="CO-04", title="Swap furniture")
    text = summary(co)
    assert "Changed: Chair, qty 2 to 3: +₹1,500.00" in text
    assert "Total difference: ₹0.00" in text
