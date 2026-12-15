import random

import numpy as np
import pytest

from leakage_audit.seed import CALIB_SEEDS, EVAL_SEEDS, set_global_seed, spawn_seeds


def test_seed_lists_are_fixed():
    assert EVAL_SEEDS == (15, 23, 37, 42, 51, 79, 86, 91, 105, 117)
    assert CALIB_SEEDS == (1, 2, 3, 4, 5)


def test_eval_seeds_are_ten_unique():
    assert len(EVAL_SEEDS) == 10
    assert len(set(EVAL_SEEDS)) == 10


def test_calib_and_eval_seeds_are_disjoint():
    assert set(CALIB_SEEDS).isdisjoint(EVAL_SEEDS)


def test_spawn_seeds_is_deterministic():
    assert spawn_seeds(42) == spawn_seeds(42)
    assert spawn_seeds(42, n=6)[:4] == spawn_seeds(42, n=4)


def test_spawn_seeds_children_are_distinct_and_in_range():
    kids = spawn_seeds(42, n=4)
    assert len(kids) == 4 and len(set(kids)) == 4
    assert all(0 <= k < 2**32 for k in kids)


def test_different_parent_seeds_give_different_children():
    assert spawn_seeds(15) != spawn_seeds(23)


def test_spawn_seeds_validates_input():
    with pytest.raises(ValueError):
        spawn_seeds(42, n=0)
    with pytest.raises(ValueError):
        spawn_seeds(-1)


def test_set_global_seed_is_reproducible():
    set_global_seed(42)
    a = (random.random(), float(np.random.rand()))
    set_global_seed(42)
    b = (random.random(), float(np.random.rand()))
    assert a == b
