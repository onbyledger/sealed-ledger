import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import seal as S  # noqa: E402


@pytest.fixture
def book(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "timestamp", lambda path: 0)
    private, seals, log, state = tmp_path / "private", tmp_path / "seals", tmp_path / "trades.jsonl", tmp_path / "state.json"
    private.mkdir()
    (private / "sources.txt").write_text(str(tmp_path / "*.json*"))
    log.write_bytes(b"one\n")
    state.write_bytes(b"A")
    S.seal(private, seals, "2026-01-01")
    log.write_bytes(b"one\ntwo\n")
    S.seal(private, seals, "2026-01-02")
    state.write_bytes(b"BB")
    S.seal(private, seals, "2026-01-03")
    return private, seals, str(log), str(state)


def test_every_day_can_be_rebuilt(book):
    private, seals, log, state = book
    assert [S.rebuild(private, "2026-01-0%d" % d, log) for d in (1, 2, 3)] == [b"one\n", b"one\ntwo\n", b"one\ntwo\n"]
    assert [S.rebuild(private, "2026-01-0%d" % d, state) for d in (1, 2, 3)] == [b"A", b"A", b"BB"]
    assert [S.reveal(private, seals, "2026-01-0%d" % d) for d in (1, 2, 3)] == [2, 2, 2]


def test_rewriting_the_past_is_detected(book):
    private, seals, _, _ = book
    f = S.manifest_path(private, "2026-01-02")
    f.write_bytes(f.read_bytes().replace(b'"size": 8', b'"size": 9'))
    with pytest.raises(ValueError):
        S.reveal(private, seals, "2026-01-02")


def test_a_day_cannot_be_dropped_or_added_later(book):
    private, seals, _, _ = book
    with pytest.raises(ValueError):
        S.seal(private, seals, "2025-12-31")
    (seals / "2026-01-02.txt").unlink()
    with pytest.raises(ValueError):
        S.chain(seals)


def test_same_records_give_different_seals(book):
    private, seals, _, _ = book
    S.seal(private, seals, "2026-01-04")
    S.seal(private, seals, "2026-01-05")
    rows = S.chain(seals)
    assert len(rows) == 5 and rows[3][1] != rows[4][1]


def test_an_interrupted_day_starts_again(book):
    private, seals, _, _ = book
    (private / "2026-01-04.partial").mkdir()
    S.seal(private, seals, "2026-01-04")
    assert S.reveal(private, seals, "2026-01-04") == 2


def test_no_records_is_an_error_not_an_empty_seal(book, tmp_path):
    private, seals, _, _ = book
    (private / "sources.txt").write_text(str(tmp_path / "nothing" / "*"))
    with pytest.raises(ValueError):
        S.seal(private, seals, "2026-01-04")
    assert len(S.chain(seals)) == 3


def test_nothing_private_in_the_public_files(book):
    _, seals, _, _ = book
    text = "".join(f.read_text() for f in seals.glob("*"))
    assert "trades" not in text and "one" not in text and len(text.split()) == 9
