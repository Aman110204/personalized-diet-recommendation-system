from rules.rule_engine import filter_by_health


def test_filter_by_health_removes_avoided_items():
    items = ["white_rice", "dal", "fried_paneer", "vegetable_soup"]
    filtered = filter_by_health(items, ["diabetes"])
    assert "white_rice" not in filtered
    assert "fried_paneer" not in filtered
    assert "dal" in filtered
