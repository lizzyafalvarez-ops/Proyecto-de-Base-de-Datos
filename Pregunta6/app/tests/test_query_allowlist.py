import pytest

from app.db.query_allowlist import QUERIES, get_allowlisted_query


def test_allowlist_contains_approved_queries_only():
    keys = {query.key for query in QUERIES}
    assert keys == {"Ej3_a_.sql", "Eje_b_.sql", "Eje_c_.sql", "Eje_e_.sql", "consulta_d.sql"}
    assert "consulta_i.sql" not in keys


def test_allowlist_rejects_arbitrary_sql():
    with pytest.raises(ValueError):
        get_allowlisted_query("DELETE FROM Usuario")
