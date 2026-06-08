# twenty48

**2048 in your terminal.** Slide the tiles with the arrow keys (or WASD), merge matching numbers, and try to reach the **2048** tile. A [Textual](https://textual.textualize.io/) TUI game.

This is **project #20** in a series and a deliberate change of pace — the one modality the series hadn't done: a **game** (a state machine + a render loop, not a tool or an app). The board logic is pure and fully unit-tested; the UI is tested headlessly with Textual's pilot.

## Install & play

```bash
git clone https://github.com/ifleonlabs/twenty48.git
cd twenty48
uv sync
twenty48            # or: twenty48 play
```

## Controls

| Key | Action |
|---|---|
| Arrow keys / `W` `A` `S` `D` | slide tiles up / left / down / right |
| `N` | new game |
| `Ctrl+Q` | quit |

Each move slides all tiles in that direction; equal neighbors merge once (and add to your score). After every move a new `2` (or occasionally `4`) appears. Reach **2048** to win — or fill the board with no moves left and it's game over.

## How it works

The rules live in `board.py` as pure functions — no UI, no globals, randomness injected:

```python
from twenty48 import slide, Game
import random

slide([[2, 2, 0, 0], [0]*4, [0]*4, [0]*4], "left")
# -> ([[4, 0, 0, 0], ...], 4, True)   # (new grid, gained score, moved?)

game = Game(rng=random.Random(0))     # seedable for deterministic play
game.move("left")
print(game.score, game.max_tile, game.won, game.over)
```

A move is just "merge every row to the left" applied to a transformed view of the grid: **right** reverses the rows, **up** transposes, **down** transposes and reverses. That one idea covers all four directions.

## Development

```bash
uv sync
uv run pytest        # board logic (deterministic) + a headless UI test (Textual pilot)
```

## Project layout

```
twenty48/
├── pyproject.toml
├── main.py
├── src/twenty48/
│   ├── board.py        # pure game logic: merge_left, slide, Game
│   ├── app.py          # the Textual UI (grid of colored tiles)
│   └── cli.py          # `twenty48` / `twenty48 play`
└── tests/
```

## License

MIT
