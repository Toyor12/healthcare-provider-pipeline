"""
Main pipeline orchestrator for the Healthcare Provider Data Pipeline.
Runs extract, transform, and load stages in sequence with timing,
error handling, and summary reporting.
"""
import logging
import time
from pathlib import Path
from rich.console import Console
from rich.table import Table

from extract import run_extraction
from transform import run_transformation
from load import load_providers

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
console = Console()


def run_pipeline() -> None:
    """Run the full ETL pipeline end to end."""
    console.rule("[bold blue]Healthcare Provider Pipeline")
    results = {}
    stages = [
        ("Extract", run_extraction, [], {}),
        ("Transform", run_transformation, [], {}),
        ("Load", load_providers, [], {}),
    ]

    for stage_name, func, args, kwargs in stages:
        console.print(f"\n[yellow]Starting {stage_name}...[/yellow]")
        start = time.time()
        try:
            result = func(*args, **kwargs)
            elapsed = round(time.time() - start, 2)
            results[stage_name] = {
                "status": "SUCCESS",
                "result": str(result),
                "elapsed": elapsed,
            }
            console.print(
                f"[green]✓ {stage_name} complete in {elapsed}s[/green]"
            )
        except Exception as e:
            elapsed = round(time.time() - start, 2)
            results[stage_name] = {
                "status": "FAILED",
                "result": str(e),
                "elapsed": elapsed,
            }
            console.print(f"[red]✗ {stage_name} failed: {e}[/red]")
            raise

    console.rule("[bold blue]Pipeline Summary")
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Stage")
    table.add_column("Status")
    table.add_column("Output")
    table.add_column("Time (s)")

    for stage, info in results.items():
        status_colour = "green" if info["status"] == "SUCCESS" else "red"
        table.add_row(
            stage,
            f"[{status_colour}]{info['status']}[/{status_colour}]",
            info["result"],
            str(info["elapsed"]),
        )
    console.print(table)


if __name__ == "__main__":
    run_pipeline()
