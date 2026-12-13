"""The frozen Wangpai cue pack (docs/wangpai-cues.md) and what Cues.find reports for a comment."""

from __future__ import annotations

import hashlib
import re
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest
import yaml

from echotrace.wangpai import PACK, Cues, strip_hashtags

BJ = timezone(timedelta(hours=8))
DOC = PACK.parents[1] / "docs" / "wangpai-cues.md"
AFTER_ALL = datetime(2020, 6, 1, tzinfo=BJ)  # phase G: no channel is early


@pytest.fixture(scope="module")
def cues() -> Cues:
    return Cues()


def test_the_pack_is_the_frozen_one() -> None:
    # Frozen before W1 rows 2-48 were read: a change is a new version file, never an edit.
    digest = hashlib.sha256(PACK.read_bytes()).hexdigest()
    assert digest == "e07422ff0515f3476377cb4efb6616f740679acace9c08a52f2dc4699e8956d9"


def test_the_pack_has_the_doc_channels_and_phases_in_order(cues: Cues) -> None:
    assert cues.version == "1.0.0"
    assert [c.name for c in cues.channels] == [
        "S-a", "S-c", "K", "M", "G", "P", "I", "I-other", "N", "N-attr", "L0-o",
    ]  # fmt: skip
    assert cues.phase_names == ("A", "B", "C", "D", "E", "F", "G")


def test_every_term_written_in_the_pack_is_in_the_signed_off_doc() -> None:
    # The pack must not carry a cue the doc (what Yuhan signed off) does not list.
    data = yaml.safe_load(PACK.read_text(encoding="utf-8"))
    terms = [*data["hostile"], *data["r_atm"]]
    for ch in data["channels"].values():
        for r in ch["rules"]:
            terms += [*r["cues"], *r.get("with", [])]
    doc = DOC.read_text(encoding="utf-8")
    missing = [t for t in terms if not t.startswith("@") and t not in doc]
    assert not missing


# Hashtags and cues (written escaped: source files are ASCII)
TAG_AWKWARD = (
    "\u8bb8\u98de\u56de\u5e94\u8d85\u5973\u91cd\u805a\u5c34\u5c2c"  # the "awkward reunion" hashtag
)
TAG_SHOW = "\u738b\u724c\u5bf9\u738b\u724c"  # the 2020 show
TAG_GAOSHI = "\u8bb8\u98de\u53c8\u641e\u4e8b\u60c5"  # the "stirring trouble again" hashtag
AWKWARD = "\u5c34\u5c2c"  # R-atm
SUPPORT = "\u652f\u6301"
DISGUST = "\u6076\u5fc3"  # lexicon hostility
PENGCI = "\u78b0\u74f7"  # pack hostile and L0-o
RENPIN = "\u4eba\u54c1"  # S-c, needs Lina or a reply word
LINA = "\u5389\u5a1c"
REPLY = "\u56de\u590d"
BAD_LUCK = "\u5012\u9709"  # contains a Lina alias, excluded by the lexicon
XIANGYOU = "\u76f8\u7531\u5fc3\u751f"  # P, needs Lina or another P cue
TWO_FACED = "\u4e24\u9762\u4eba"  # P alone
SHOW_2012 = "\u516b\u96f6\u4e0a\u7ebf"  # N (lexicon source_2012) and N-attr
GAOMI = "\u544a\u5bc6"  # N (lexicon narrative)
MANAGER = "\u7ecf\u7eaa\u4eba"  # M
OLD_CP = "\u8001cp"  # I


def test_hashtag_text_is_not_matched_but_kept() -> None:
    body, tags = strip_hashtags(f"#{TAG_AWKWARD}# {SUPPORT}\uff03{TAG_SHOW}\uff03")
    assert AWKWARD not in body and TAG_SHOW not in body
    assert tags == (TAG_AWKWARD, TAG_SHOW)  # the full-width form too


def test_a_cue_only_in_the_hashtag_is_not_found(cues: Cues) -> None:
    assert cues.find(f"#{TAG_AWKWARD}# {SUPPORT}", AFTER_ALL).r_atm == frozenset()
    assert cues.find(f"#{TAG_GAOSHI}# {SUPPORT}", AFTER_ALL).hostile == frozenset()
    assert cues.find(f"{SUPPORT}{AWKWARD}", AFTER_ALL).r_atm == {AWKWARD}


def test_step_1_holds_the_lexicon_hostility_group_and_the_pack_terms(cues: Cues) -> None:
    assert cues.find(f"{DISGUST} {PENGCI}", AFTER_ALL).hostile == {DISGUST, PENGCI}


def test_a_with_condition_needs_one_of_its_terms(cues: Cues) -> None:
    assert "S-c" not in cues.find(RENPIN, AFTER_ALL).channels
    assert cues.find(f"{LINA} {RENPIN}", AFTER_ALL).channels["S-c"] == {RENPIN}
    assert cues.find(f"{RENPIN} {REPLY}", AFTER_ALL).channels["S-c"] == {RENPIN}


def test_a_lina_alias_inside_an_excluded_word_does_not_meet_the_condition(cues: Cues) -> None:
    found = cues.find(f"{BAD_LUCK} {RENPIN}", AFTER_ALL)
    assert "S-c" not in found.channels and not found.names_lina


def test_a_channel_reference_needs_another_cue_of_that_channel(cues: Cues) -> None:
    assert "P" not in cues.find(XIANGYOU, AFTER_ALL).channels
    assert cues.find(f"{XIANGYOU} {TWO_FACED}", AFTER_ALL).channels["P"] == {XIANGYOU, TWO_FACED}
    assert cues.find(f"{LINA} {XIANGYOU}", AFTER_ALL).channels["P"] == {XIANGYOU}


def test_a_cue_does_not_meet_its_own_condition(cues: Cues) -> None:
    alone = cues.find(SHOW_2012, AFTER_ALL).channels
    assert alone.get("N") == {SHOW_2012} and "N-attr" not in alone
    assert cues.find(f"{SHOW_2012} {GAOMI}", AFTER_ALL).channels["N-attr"] == {SHOW_2012}


def test_l0_o_is_found_only_when_no_other_channel_is(cues: Cues) -> None:
    assert cues.find(PENGCI, AFTER_ALL).channels == {"L0-o": {PENGCI}}
    assert set(cues.find(f"{PENGCI} {MANAGER}", AFTER_ALL).channels) == {"M"}


def test_a_channel_before_its_date_is_reported_early(cues: Cues) -> None:
    text = OLD_CP
    before = datetime(2020, 5, 7, 11, 4, 59, tzinfo=BJ)
    on = datetime(2020, 5, 7, 11, 5, tzinfo=BJ)
    assert cues.find(text, before).early == {"I"}
    assert cues.find(text, on).early == frozenset()
    assert cues.find(text, before).channels["I"] == {OLD_CP}  # still reported


@pytest.mark.parametrize(
    ("at", "phase"),
    [
        (datetime(2020, 4, 3, 21, 9, 59, tzinfo=BJ), None),
        (datetime(2020, 4, 3, 21, 10, tzinfo=BJ), "A"),
        (datetime(2020, 4, 6, 10, 56, 23, tzinfo=BJ), "B"),
        (datetime(2020, 4, 6, 10, 56, 24, tzinfo=BJ), "C"),
        (datetime(2020, 4, 6, 2, 56, 24, tzinfo=UTC), "C"),  # same instant, given in UTC
        (datetime(2020, 5, 13, tzinfo=BJ), "G"),
    ],
)
def test_phase_starts_are_inclusive_and_offset_aware(
    cues: Cues, at: datetime, phase: str | None
) -> None:
    assert cues.phase(at) == phase


def test_a_time_without_offset_is_refused(cues: Cues) -> None:
    with pytest.raises(ValueError, match="offset"):
        cues.phase(datetime(2020, 4, 6, 10, 56, 24))


def test_the_boundary_hour_is_the_hour_before_b(cues: Cues) -> None:
    inside = cues.find("x", datetime(2020, 4, 5, 17, 30, tzinfo=BJ))
    assert inside.boundary and inside.phase == "A"
    start_b = cues.find("x", datetime(2020, 4, 5, 17, 59, tzinfo=BJ))
    assert not start_b.boundary and start_b.phase == "B"


def test_names_are_reported(cues: Cues) -> None:
    f = cues.find("xf\u548c\u5389\u5a1c", AFTER_ALL)
    assert f.names_xufei and f.names_lina
    assert not cues.find("xf88", AFTER_ALL).names_xufei  # a Latin alias only as a whole word


def _pack(tmp_path: Path, edit: str, new: str) -> Path:
    text = PACK.read_text(encoding="utf-8")
    assert text.count(edit) == 1
    p = tmp_path / "cues.yaml"
    p.write_text(text.replace(edit, new), encoding="utf-8")
    return p


@pytest.mark.parametrize(
    ("edit", "new", "error"),
    [
        ("version: 1.0.0", "version: 1.0.0\nlabels: []", "keys"),
        ("lexicon: 0.3.0", "lexicon: 0.2.0", "lexicon"),
        ("with: ['@N']", "with: ['@nope']", "@nope"),
        ("with: ['@N']", "with: ['@L0-o']", "@L0-o"),  # a channel later in the file
        ("  G: '2020-05-13T00:00:00+08:00'", "  G: 2020-05-13T00:00:00+08:00", "quote"),
        ("  G: '2020-05-13T00:00:00+08:00'", "  G: '2020-05-13T00:00:00'", "offset"),
        ("  G: '2020-05-13T00:00:00+08:00'", "  G: '2020-04-01T00:00:00+08:00'", "order"),
        ("r_atm: [\u5c34\u5c2c,", "r_atm: [0603,", "not strings"),
        ("  M:\n", "  narrative:\n", "ambiguous"),
    ],
)
def test_a_malformed_pack_is_refused(tmp_path: Path, edit: str, new: str, error: str) -> None:
    with pytest.raises(ValueError, match=re.escape(error)):
        Cues(_pack(tmp_path, edit, new))
