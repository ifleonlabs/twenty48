"""Command-line entry point for twenty48."""

from __future__ import annotations

import typer

app = typer.Typer(
    help="2048 in your terminal. Run 'twenty48 play' (or just 'twenty48').",
    add_completion=False,
    invoke_without_command=True,
)


@app.callback()
def _default(ctx: typer.Context) -> None:
    # Bare `twenty48` launches the game; subcommands still work.
    if ctx.invoked_subcommand is None:
        play()


@app.command()
def play() -> None:
    """Launch the game."""
    from .app import Twenty48

    Twenty48().run()


if __name__ == "__main__":
    app()
