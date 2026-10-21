"""The command line picks the layout and the crowd size."""

import pytest

from crowdmovement.app import parse_args


def test_defaults_to_a_hundred_people_around_a_central_obstacle() -> None:
    args = parse_args([])
    assert (args.layout, args.crowd_size) == ("central-obstacle", 100)


def test_takes_the_layout_and_crowd_size_given() -> None:
    args = parse_args(["funnel", "--crowd-size", "50"])
    assert (args.layout, args.crowd_size) == ("funnel", 50)


def test_rejects_an_unknown_layout() -> None:
    with pytest.raises(SystemExit):
        parse_args(["nowhere"])


@pytest.mark.parametrize("crowd_size", ["0", "-1"])
def test_rejects_a_crowd_of_nobody(crowd_size: str) -> None:
    with pytest.raises(SystemExit):
        parse_args(["--crowd-size", crowd_size])


def test_rejects_a_crowd_too_large_for_the_layout() -> None:
    with pytest.raises(SystemExit):
        parse_args(["bottleneck", "--crowd-size", "10000"])


def test_rejects_a_negative_seed() -> None:
    with pytest.raises(SystemExit):
        parse_args(["--seed", "-1"])


def test_takes_a_zero_seed() -> None:
    assert parse_args(["--seed", "0"]).seed == 0
