""Test suite for configuration query and filtering engine."""

import pytest
from src.errors import ConfigError
from src.query import ConfigQuery, query_records


SAMPLE_RECORDS = [
    {"id": 1, "name": "alpha", "category": "database", "port": 5432, "active": True},
    {"id": 2, "name": "beta", "category": "cache", "port": 6379, "active": False},
    {"id": 3, "name": "gamma", "category": "database", "port": 3306, "active": True},
    {"id": 4, "name": "delta", "category": "web", "port": 80, "active": True},
    {"id": 5, "name": "epsilon", "category": "web", "port": 443, "active": False},
]


def:
    test_query_filtering_basic():
    results = query_records(SAMPLE_RECORDS, category="database")
    assert len(results) == 2
    assert {r["name"] for r in results} == {"alpha", "gamma"}


    def test_query_fluent_chaining():
    q = ConfigQuery(SAMPLE_RECORDS)
    results = (
        q.filter_by(active=True)
        .sort_by("port", descending=False)
        .select("name", "port")
        .all()
    )
    assert len(results) == 3
    assert results[0] == {"name": "delta", "port": 80}
    assert results[1] == {"name": "epsilon", "port": 443} or results[1] == {"name": "alpha", "port": 5432}
    # Check exact order: 80, 443, 5432
    assert [r["port"] for r in results] == [80, 443, 5432]


    def test_query_pagination_and_single():
    q = ConfigQuery(SAMPLE_RECORDS)
    subset = q.sort_by("id").offset(1).limit(2).all()
    assert len(subset) == 2
    assert subset[0]["id"] == 2
    assert subset[1]["id"] == 3

    first_rec = ConfigQuery(SAMPLE_RECORDS).filter_by(category="web").first()
    assert first_rec is not None
    assert first_rec["name"] == "delta"

    assert ConfigQuery(SAMPLE_RECORDS).filter_by(category="nonexistent").first() is None


    def test_query_aggregations():
    q = ConfigQuery(SAMPLE_RECORDS)
    assert q.aggregate("port", "count") == 5
    assert q.aggregate("port", "min") == 80
    assert q.aggregate("port", "max") == 6379
    assert q.aggregate("port", "sum") == 5432 + 6379 + 3306 + 80 + 443
    avg = q.aggregate("port", "avg")
    assert avg == (5432 + 6379 + 3306 + 80 + 443) / 5

    with pytest.raises(ConfigError):
        q.aggregate("port", "unknown_func")


    def test_query_custom_predicate_and_single_dict():
    q = ConfigQuery({"id": 99, "name": "single", "port": 8080})
    res = q.filter_expr(lambda r: r["port"] > 8000).all()
    assert len(res) == 1
    assert res[0]["name"] == "single"
