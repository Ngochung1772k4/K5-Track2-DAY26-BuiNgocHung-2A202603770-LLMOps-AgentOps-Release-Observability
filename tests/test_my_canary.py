"""B1 — test của riêng mình cho StickyRouter (canary giữ nguyên bundle theo session).

Các test dưới đây phải FAIL nếu `assign` "bốc thăm lại" theo tỉ lệ hiện tại ở mỗi lượt
(tức là trả về `bucket(sid) < canary_percent` mà không nhớ assignment cũ).
"""

from lab.canary import StickyRouter


def _sessions(n=400):
    return [f"T{i:04d}" for i in range(n)]


def test_ramp_up_does_not_move_open_stable_sessions_to_canary():
    """Session mở lúc 5% và được gán stable phải ở lại stable khi tăng lên 25% rồi 50%."""
    r = StickyRouter()
    r.set_percent(5)
    first = {sid: r.assign(sid) for sid in _sessions()}
    # Có những session stable nằm trong bucket 5..49: nếu bốc thăm lại sẽ bị đẩy sang canary.
    movers = [sid for sid, c in first.items() if c == "stable" and r.bucket(sid) < 50]
    assert movers, "dữ liệu test phải có session sẽ bị đổi cohort nếu router bốc thăm lại"
    for pct in (25, 50):
        r.set_percent(pct)
        for sid in _sessions():  # lượt hội thoại tiếp theo của mọi ticket đang mở
            assert r.assign(sid) == first[sid]


def test_ramp_down_keeps_canary_sessions_on_canary():
    """Giảm tỉ lệ (50% -> 5%) cũng không được kéo session canary đang mở về stable giữa chừng."""
    r = StickyRouter()
    r.set_percent(50)
    first = {sid: r.assign(sid) for sid in _sessions()}
    r.set_percent(5)
    assert all(r.assign(sid) == c for sid, c in first.items())


def test_new_sessions_follow_current_percent():
    """Session MỚI dùng tỉ lệ hiện tại: tăng từ 5% lên 50% thì session mới vào canary nhiều hơn."""
    r = StickyRouter()
    r.set_percent(5)
    early = [r.assign(f"A{i}") for i in range(400)]
    r.set_percent(50)
    late = [r.assign(f"B{i}") for i in range(400)]
    assert early.count("canary") < late.count("canary")
    for i in range(400):  # đúng luật bucket < percent tại thời điểm gán
        assert (late[i] == "canary") == (r.bucket(f"B{i}") < 50)


def test_abort_drains_canary_and_routes_new_sessions_to_stable():
    r = StickyRouter()
    r.set_percent(50)
    first = {sid: r.assign(sid) for sid in _sessions(100)}
    drained = r.abort()
    expected = sorted(sid for sid, c in first.items() if c == "canary")
    assert drained == expected and drained == sorted(drained)
    assert r.canary_percent == 0 and r.aborted
    # Session canary đang mở vẫn giữ cohort cũ (được drain có kiểm soát, không bị cắt ngang).
    assert all(r.assign(sid) == c for sid, c in first.items())
    # Session mới luôn đi stable sau abort, kể cả khi ai đó lỡ set lại tỉ lệ.
    r.set_percent(100)
    assert all(r.assign(f"N{i}") == "stable" for i in range(100))


def test_end_session_releases_assignment():
    r = StickyRouter()
    r.set_percent(100)
    assert r.assign("X1") == "canary"
    r.end_session("X1")
    assert "X1" not in r.assignments
    r.set_percent(0)
    assert r.assign("X1") == "stable"  # ticket mới cùng id được gán lại theo tỉ lệ hiện tại
