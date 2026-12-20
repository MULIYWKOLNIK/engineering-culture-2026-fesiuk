from types import SimpleNamespace

from app import archive


def test_third_read_at_rotation_uses_only_current_sample(monkeypatch):
    now = 0
    monkeypatch.setattr(archive, "time", SimpleNamespace(monotonic=lambda: now))
    window = archive.RecentWindow()
    assert window.observe(10) is None
    assert window.observe(20) is None
    now = archive.WINDOW_SECONDS
    assert window.observe(0) == 0
    assert window.observe(2) is None
    assert window.observe(6) is None
    assert window.observe(8) == 4
    now += archive.WINDOW_SECONDS
    assert window.observe(1) is None
    assert window.observe(2) is None
    assert window.observe(5) == 2.67
