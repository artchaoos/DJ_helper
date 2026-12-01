"""CLI entry point for DJ Gear & Gig Setup Planner."""

import sys
import json
import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from src.agent import run_agent


def main():
    """Main CLI entry point."""
    load_dotenv()
    console = Console()

    # Get API key
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        console.print("[red]✗ GROQ_API_KEY not found in environment. Copy .env.example to .env and set your key.[/red]")
        sys.exit(1)

    # Get user request
    if len(sys.argv) < 2:
        console.print("[yellow]Usage: python main.py \"<your gig request>\"[/yellow]")
        console.print("\nExample:")
        console.print('  python main.py "I need gear for 100-guest rooftop party in Berlin, budget €350"')
        sys.exit(1)

    user_request = " ".join(sys.argv[1:])

    # Display banner
    console.print(Panel.fit(
        "[bold cyan]DJ Gear & Gig Setup Planner[/bold cyan]\n"
        "[dim]AI-powered equipment planning with tool-calling validation[/dim]",
        border_style="cyan"
    ))
    console.print(f"\n[bold]Request:[/bold] {user_request}\n")

    # Run agent
    try:
        result = run_agent(user_request, groq_api_key, max_iterations=10)
        final_plan = result["final_plan"]
        conversation_log = result["conversation_log"]
        total_iterations = result["total_iterations"]

        # Display results
        console.print("\n" + "="*80)
        console.print(Panel.fit(
            f"[bold green]✓ Setup Plan Complete[/bold green] ({total_iterations} iterations)",
            border_style="green"
        ))

        # Summary table
        summary_table = Table(title="Gig Summary", show_header=False, border_style="blue")
        summary_table.add_column("Field", style="cyan", width=25)
        summary_table.add_column("Value", style="white")

        summary_table.add_row("Gig Title", final_plan.gig_title)
        summary_table.add_row("Venue", final_plan.venue_summary)
        summary_table.add_row("Total Cost", f"€{final_plan.total_cost_eur:.2f}")
        summary_table.add_row("Total Power", f"{final_plan.total_power_watts}W")
        summary_table.add_row("Checklist", final_plan.checklist_file_path)

        console.print(summary_table)

        # Gear table
        gear_table = Table(title="Selected Gear", border_style="green")
        gear_table.add_column("Role", style="cyan")
        gear_table.add_column("Model", style="white")
        gear_table.add_column("Price (EUR)", justify="right", style="yellow")
        gear_table.add_column("Specs", style="dim")
        gear_table.add_column("Rental Link", style="blue")

        for item in final_plan.selected_gear:
            gear_table.add_row(
                item.role,
                item.model,
                f"€{item.rental_price_eur:.2f}",
                item.specs,
                item.rental_url
            )

        console.print("\n", gear_table)

        # Wiring notes
        console.print(Panel(
            final_plan.wiring_diagram_notes,
            title="[bold]Cable Routing & Wiring[/bold]",
            border_style="magenta"
        ))

        # Replanning notes (if any)
        if final_plan.replanning_notes:
            console.print(Panel(
                final_plan.replanning_notes,
                title="[bold yellow]Replanning Notes[/bold yellow]",
                border_style="yellow"
            ))

        # Save full trace
        traces_dir = Path("traces")
        traces_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        trace_file = traces_dir / f"run_{timestamp}.json"

        trace_data = {
            "timestamp": datetime.now().isoformat(),
            "user_request": user_request,
            "final_plan": final_plan.model_dump(),
            "conversation_log": conversation_log,
            "total_iterations": total_iterations
        }

        with open(trace_file, "w", encoding="utf-8") as f:
            json.dump(trace_data, f, indent=2, ensure_ascii=False)

        console.print(f"\n[dim]Full trace saved to: {trace_file}[/dim]")
        console.print(f"[dim]Checklist saved to: {final_plan.checklist_file_path}[/dim]")

    except Exception as e:
        console.print(f"\n[red]✗ Error: {e}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()
