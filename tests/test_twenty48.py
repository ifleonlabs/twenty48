"""Tests for twenty48 — deterministic board logic + a headless UI test."""

from __future__ import annotations

import random

from twenty48 import Game, merge_left, slide
from twenty48.app import Twenty48
from twenty48.board import empty_grid


# --- merge_left ----------------------------------------------------------
def test_merge_pairs():
    assert merge_left([2, 2, 0, 0]) == ([4, 0, 0, 0], 4)
    assert merge_left([2, 0, 2, 0]) == ([4, 0, 0, 0], 4)
    assert merge_left([2, 2, 2, 2]) == ([4, 4, 0, 0], 8)
    assert merge_left([4, 4, 8, 0]) == ([8, 8, 0, 0], 8)


def test_merge_only_once_per_move():
    # [2,2,4] must become [4,4], not merge into 8.
    assert merge_left([2, 2, 4, 0]) == ([4, 4, 0, 0], 4)


def test_merge_no_change():
    assert merge_left([2, 4, 2, 0]) == ([2, 4, 2, 0], 0)


# --- slide (directions) --------------------------------------------------
def test_slide_left_and_right():
    grid = [[0, 2, 0, 2], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
    assert slide(grid, "left")[0][0] == [4, 0, 0, 0]
    assert slide(grid, "right")[0][0] == [0, 0, 0, 4]


def test_slide_up_and_down():
    grid = [[2, 0, 0, 0], [2, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
    up, _, moved = slide(grid, "up")
    assert moved and up[0][0] == 4 and up[1][0] == 0
    down, _, _ = slide(grid, "down")
    assert down[3][0] == 4 and down[0][0] == 0


def test_slide_reports_no_move():
    grid = [[2, 4, 2, 4], [4, 2, 4, 2], [2, 4, 2, 4], [4, 2, 4, 2]]
    assert slide(grid, "left")[2] is False  # nothing can move/merge


# --- Game ----------------------------------------------------------------
def test_new_game_spawns_two_tiles():
    g = Game(rng=random.Random(0))
    filled = sum(1 for row in g.grid for c in row if c)
    assert filled == 2


def test_move_updates_score_and_spawns():
    g = Game(grid=[[2, 2, 0, 0]] + empty_grid()[1:], rng=random.Random(1))
    assert g.move("left") is True
    assert g.score == 4                         # the 2+2 merge
    assert g.grid[0][0] == 4
    # a new tile spawned, so the board now has 2 non-empty cells.
    assert sum(1 for row in g.grid for c in row if c) == 2


def test_move_that_does_nothing_returns_false():
    g = Game(grid=[[2, 4, 2, 4], [4, 2, 4, 2], [2, 4, 2, 4], [4, 2, 4, 2]],
             rng=random.Random(0))
    assert g.move("left") is False and g.score == 0


def test_win_detection():
    g = Game(grid=[[1024, 1024, 0, 0]] + empty_grid()[1:], rng=random.Random(0))
    g.move("left")
    assert g.won and g.max_tile == 2048


def test_lost_when_no_moves():
    g = Game(grid=[[2, 4, 2, 4], [4, 2, 4, 2], [2, 4, 2, 4], [4, 2, 4, 8]],
             rng=random.Random(0))
    assert g.has_moves() is False


# --- UI (Textual pilot) --------------------------------------------------
async def test_app_moves_on_keypress():
    g = Game(grid=[[2, 2, 0, 0]] + empty_grid()[1:], rng=random.Random(2))
    app = Twenty48(game=g)
    async with app.run_test() as pilot:
        await pilot.press("left")
        await pilot.pause()
        assert app.game.score == 4          # the merge happened via the key
        assert app.game.grid[0][0] == 4
