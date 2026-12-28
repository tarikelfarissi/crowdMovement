"""The command line picks the layout and the crowd size."""

import pytest

from crowdmovement.app import parse_args, walk_away
from crowdmovement.person import Person


def test_defaults_to_a_full_room_around_a_central_obstacle() -> None:
    args = parse_args([])
    assert (args.layout, args.crowd_size) == ("central-obstacle", 213)


def test_takes_the_layout_and_crowd_size_given() -> None:
    args = parse_args(["funnel", "--crowd-size", "50"])
    assert (args.layout, args.crowd_size) == ("funnel", 50)


def test_rejects_an_unknown_layout() -> None:
    with pytest.raises(SystemExit):
        parse_args(["nowhere"])


def test_rejects_a_crowd_of_nobody() -> None:
    with pytest.raises(SystemExit):
        parse_args(["--crowd-size", "0"])


def test_cuts_a_crowd_too_large_for_the_layout(capsys: pytest.CaptureFixture[str]) -> None:
    assert parse_args(["bottleneck", "--crowd-size", "10000"]).crowd_size == 420
    assert "420" in capsys.readouterr().out


def test_a_person_who_left_walks_on_and_shrinks_until_they_disappear() -> None:
    person = Person(5 + 5j, velocity=1j)
    leaving = walk_away([person])
    assert person.position.imag > 5
    assert 0 < person.radius < Person.RADIUS_MEAN
    for _ in range(100):
        leaving = walk_away(leaving)
    assert leaving == []


def test_rejects_a_negative_seed() -> None:
    with pytest.raises(SystemExit):
        parse_args(["--seed", "-1"])


def test_takes_a_zero_seed() -> None:
    assert parse_args(["--seed", "0"]).seed == 0
