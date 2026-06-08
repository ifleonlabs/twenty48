"""The Textual UI for 2048: a 4x4 grid of colored tiles, arrow/WASD controls."""

from __future__ import annotations

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Center, Grid, Vertical
from textual.widgets import Footer, Header, Label, Static

from .board import SIZE, Game

# Tile background by value; text is dark on the bright (>=8) tiles.
TILE_BG = {
    0: "#172033", 2: "#27324a", 4: "#33415e", 8: "#c98a3c", 16: "#d17b2f",
    32: "#dc6a44", 64: "#e35535", 128: "#e6c544", 256: "#e6bf36", 512: "#e6ba28",
    1024: "#e6b41a", 2048: "#22c55e",
}


class Twenty48(App):
    CSS = """
    Screen { align: center middle; }
    #wrap { width: auto; height: auto; }
    #score { text-align: center; text-style: bold; color: $accent; padding: 1 0; }
    #board {
        grid-size: 4 4; grid-gutter: 1; grid-rows: 5; grid-columns: 9;
        width: auto; height: auto; padding: 1; background: #0f172a; border: round #25324b;
    }
    .tile { content-align: center middle; text-style: bold; height: 5; width: 9; }
    #status { text-align: center; padding: 1 0; min-height: 1; }
    """
    BINDINGS = [
        Binding("up,w", "move('up')", "Up", show=False),
        Binding("down,s", "move('down')", "Down", show=False),
        Binding("left,a", "move('left')", "Left", show=False),
        Binding("right,d", "move('right')", "Right", show=False),
        Binding("n", "new_game", "New game"),
        Binding("ctrl+q", "quit", "Quit"),
    ]
    TITLE = "2048"

    def __init__(self, game: Game | None = None) -> None:
        super().__init__()
        self.game = game or Game()

    def compose(self) -> ComposeResult:
        yield Header()
        with Center():
            with Vertical(id="wrap"):
                yield Label(id="score")
                with Grid(id="board"):
                    for r in range(SIZE):
                        for c in range(SIZE):
                            yield Static("", id=f"t{r}{c}", classes="tile")
                yield Label("Arrow keys or WASD to move · N for a new game", id="status")
        yield Footer()

    def on_mount(self) -> None:
        self.refresh_board()

    def refresh_board(self) -> None:
        for r in range(SIZE):
            for c in range(SIZE):
                value = self.game.grid[r][c]
                tile = self.query_one(f"#t{r}{c}", Static)
                tile.update("" if value == 0 else str(value))
                tile.styles.background = TILE_BG.get(value, "#22c55e")
                tile.styles.color = "#0f172a" if value >= 8 else "#e8edf6"
        self.query_one("#score", Label).update(f"Score {self.game.score}   ·   Best tile {self.game.max_tile}")

        status = self.query_one("#status", Label)
        if self.game.over:
            status.update("[b red]Game over[/b red] — press N for a new game")
        elif self.game.won:
            status.update("[b green]You reached 2048![/b green] keep going, or press N for a new game")
        else:
            status.update("Arrow keys or WASD to move · N for a new game")

    def action_move(self, direction: str) -> None:
        if self.game.move(direction):
            self.refresh_board()

    def action_new_game(self) -> None:
        self.game = Game()
        self.refresh_board()
