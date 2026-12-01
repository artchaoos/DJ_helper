"""Pydantic schemas for structured output validation."""

from pydantic import BaseModel, Field


class SelectedGearItem(BaseModel):
    """Individual gear item in the final setup plan."""
    gear_id: str = Field(description="Unique identifier from catalog")
    name: str = Field(description="Human-readable gear name")
    role: str = Field(description="Role in setup (e.g., 'Main Controller', 'PA Left', 'Subwoofer', 'RCA-to-XLR Adapter')")
    model: str = Field(description="Full model name")
    rental_price_eur: float = Field(description="Rental cost in EUR")
    specs: str = Field(description="Key specs summary (power, I/O, capacity)")
    rental_url: str = Field(description="Direct link to Prague rental shop for this item")


class DJGigSetupPlan(BaseModel):
    """Complete structured output for a validated DJ gig setup."""
    gig_title: str = Field(description="Name/title of the gig")
    venue_summary: str = Field(description="Venue type, guest count, environmental notes")
    total_cost_eur: float = Field(description="Total rental cost including delivery fee")
    total_power_watts: int = Field(description="Total power draw from all active gear")
    selected_gear: list[SelectedGearItem] = Field(description="List of validated gear items")
    wiring_diagram_notes: str = Field(
        description="Step-by-step cable routing instructions (Controller → Mixer/Adapter → Speakers → Subwoofer)"
    )
    checklist_file_path: str = Field(description="Path to exported Markdown checklist")
    replanning_notes: str = Field(
        default="",
        description="Notes on any replanning steps (stock issues, port mismatches resolved, budget adjustments)"
    )
