import integrationspruefung_oesterreich as io_at


def test_counts():
    assert io_at.naturalisations(2025, "Österreich mit Ausland") == 25095
    assert io_at.naturalisations(1946, "Wien") == 28409
    assert len(io_at.naturalisations(gebiet="Wien")) == 80
    for name in io_at.TABLES:
        assert io_at.table(name)
