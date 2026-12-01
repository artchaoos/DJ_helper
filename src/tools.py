"""Streamlined tool functions for fast agent convergence (4-6 iterations)."""

import json
from pathlib import Path
from src.catalog import get_catalog, get_item_by_id


def list_catalog_by_category(category: str = "all") -> list[dict]:
    """
    Return the full compact catalog in ONE call so the agent sees all options immediately.

    Args:
        category: One of 'controller', 'speakers', 'subwoofer', 'mixer', 'cables_and_adapters', 'accessories', or 'all'

    Returns:
        List of all items in category with id, name, category, price, power, I/O, in_stock
    """
    catalog = get_catalog()

    if category == "all":
        results = catalog
    else:
        results = [item for item in catalog if item["category"] == category]

    # Return full compact view
    return [
        {
            "id": item["id"],
            "name": item["name"],
            "category": item["category"],
            "rental_price_eur": item["rental_price_eur"],
            "power_watts": item.get("power_watts", 0),
            "max_guests": item.get("max_guests", 0),
            "inputs": item["inputs"],
            "outputs": item["outputs"],
            "in_stock": item["in_stock"],
            "notes": item["notes"],
            "rental_url": item["rental_url"]
        }
        for item in results
    ]


def check_item_details(gear_id: str) -> dict:
    """
    Get full item details including Prague rental URL, or error if out of stock.

    Args:
        gear_id: Unique gear identifier from catalog

    Returns:
        Full item details with rental_url, or error if out of stock
    """
    item = get_item_by_id(gear_id)

    if not item:
        return {"error": f"Item '{gear_id}' not found in catalog."}

    if not item["in_stock"]:
        return {
            "error": f"Item '{item['name']}' (ID: {gear_id}) is currently out of stock. Select an alternative from the catalog."
        }

    return {
        "gear_id": item["id"],
        "name": item["name"],
        "category": item["category"],
        "rental_price_eur": item["rental_price_eur"],
        "power_watts": item["power_watts"],
        "max_guests": item["max_guests"],
        "inputs": item["inputs"],
        "outputs": item["outputs"],
        "notes": item["notes"],
        "rental_url": item["rental_url"],
        "status": "AVAILABLE"
    }


def validate_full_setup(gear_ids: list[str], guest_count: int, venue_type: str, max_budget_eur: float) -> dict:
    """
    Validate EVERYTHING at once: stock, RCA/XLR compatibility, power/capacity, and budget.

    Args:
        gear_ids: List of selected gear IDs
        guest_count: Expected number of guests
        venue_type: Venue description (indoor/outdoor/rooftop)
        max_budget_eur: Maximum allowed budget in EUR

    Returns:
        {"valid": bool, "total_cost_eur": float, "total_power_watts": int, "issues": list[str]}
    """
    issues = []

    # Fetch items
    items = [get_item_by_id(gid) for gid in gear_ids]
    items = [item for item in items if item is not None]

    if not items:
        return {
            "valid": False,
            "total_cost_eur": 0.0,
            "total_power_watts": 0,
            "issues": ["No valid gear items provided."]
        }

    # 1. Check stock availability
    for item in items:
        if not item["in_stock"]:
            issues.append(f"OUT OF STOCK: {item['name']} (ID: {item['id']}) - choose alternative")

    # 2. Check port compatibility (RCA/XLR)
    sources = [item for item in items if item["outputs"]]
    sinks = [item for item in items if item["category"] in ("speakers", "subwoofer") and item["inputs"]]
    adapters_mixers = [item for item in items if item["category"] in ("cables_and_adapters", "mixer")]

    if not sources:
        issues.append("No controller or mixer with outputs found.")

    if not sinks:
        issues.append("No speakers or subwoofers found.")

    if sources and sinks:
        primary_source = sources[0]
        source_outputs = set(primary_source["outputs"])

        sink_inputs = set()
        for sink in sinks:
            sink_inputs.update(sink["inputs"])

        direct_match = bool(source_outputs & sink_inputs)

        adapter_bridge = False
        if adapters_mixers:
            for adapter in adapters_mixers:
                adapter_inputs = set(adapter["inputs"])
                adapter_outputs = set(adapter["outputs"])
                if (source_outputs & adapter_inputs) and (adapter_outputs & sink_inputs):
                    adapter_bridge = True
                    break

        if not direct_match and not adapter_bridge:
            issues.append(
                f"PORT MISMATCH: {primary_source['name']} has {list(source_outputs)} outputs, "
                f"but speakers need {list(sink_inputs)} inputs. Add RCA-to-XLR cable pack or mixer."
            )

    # 3. Check speaker capacity and power
    total_capacity = sum(item.get("max_guests", 0) for item in items if item["category"] in ("speakers", "subwoofer"))
    total_power = sum(item.get("power_watts", 0) for item in items if item["category"] in ("speakers", "subwoofer"))

    venue_lower = venue_type.lower()
    required_capacity = guest_count
    required_power_base = guest_count * 5  # ~5W per guest

    if any(term in venue_lower for term in ["outdoor", "rooftop", "open-air", "terrace"]):
        required_power = int(required_power_base * 1.3)
    else:
        required_power = required_power_base

    if total_capacity < required_capacity:
        issues.append(
            f"INSUFFICIENT CAPACITY: {total_capacity} guest max, need {required_capacity}. Add more speakers/subwoofer."
        )

    if total_power < required_power:
        issues.append(
            f"INSUFFICIENT POWER: {total_power}W available, need {required_power}W for {guest_count} guests in {venue_type}."
        )

    # 4. Check budget
    gear_total = sum(item["rental_price_eur"] for item in items)
    delivery_fee = 15.0
    grand_total = gear_total + delivery_fee

    if grand_total > max_budget_eur:
        overage = grand_total - max_budget_eur
        issues.append(
            f"BUDGET EXCEEDED by €{overage:.2f}: Total €{grand_total:.2f}, Max €{max_budget_eur:.2f}. Choose cheaper alternatives."
        )

    # Result
    return {
        "valid": len(issues) == 0,
        "total_cost_eur": grand_total,
        "total_power_watts": total_power,
        "issues": issues if issues else ["All validations passed!"]
    }


def export_gig_checklist(gear_ids: list[str], wiring_notes: str, filename: str = "output/gig_checklist.md") -> str:
    """
    Export a Markdown checklist for DJ setup and cable routing.

    Args:
        gear_ids: List of selected gear IDs
        wiring_notes: Step-by-step wiring instructions
        filename: Output file path

    Returns:
        Path to saved checklist file
    """
    items = [get_item_by_id(gid) for gid in gear_ids]
    items = [item for item in items if item is not None]

    # Ensure output directory exists
    Path(filename).parent.mkdir(parents=True, exist_ok=True)

    # Build checklist
    checklist_lines = [
        "# DJ Gig Setup Checklist\n",
        "## Equipment List\n"
    ]

    for idx, item in enumerate(items, 1):
        checklist_lines.append(
            f"{idx}. **{item['name']}** ({item['category']}) — €{item['rental_price_eur']:.2f} [Rent here]({item['rental_url']})\n"
            f"   - {item['notes']}\n"
        )

    checklist_lines.append("\n## Cable Routing & Wiring\n")
    checklist_lines.append(f"{wiring_notes}\n")

    checklist_lines.append("\n## Pre-Gig Checks\n")
    checklist_lines.append("- [ ] All gear accounted for and powered on\n")
    checklist_lines.append("- [ ] Signal chain tested (audio playing through all speakers)\n")
    checklist_lines.append("- [ ] Cables secured and organized\n")
    checklist_lines.append("- [ ] Booth and speaker stands stable\n")
    checklist_lines.append("- [ ] Backup cables and power strips available\n")

    with open(filename, "w", encoding="utf-8") as f:
        f.writelines(checklist_lines)

    return filename


# Tool JSON schemas for Groq
TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "list_catalog_by_category",
            "description": "Return the FULL compact catalog in ONE call (all ~20 items with id, name, category, price, power, I/O, in_stock). Use this FIRST to see all available gear immediately without iterating.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "enum": ["controller", "speakers", "subwoofer", "mixer", "cables_and_adapters", "accessories", "all"],
                        "description": "Gear category to list (default 'all')",
                        "default": "all"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_item_details",
            "description": "Get full details for a specific gear item by ID. Returns error if out of stock.",
            "parameters": {
                "type": "object",
                "properties": {
                    "gear_id": {
                        "type": "string",
                        "description": "Unique gear identifier from catalog (e.g., 'ctrl-pioneer-ddj-800')"
                    }
                },
                "required": ["gear_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "validate_full_setup",
            "description": "Validate EVERYTHING at once: stock availability, RCA/XLR port compatibility, speaker power/capacity for venue/guests, and total budget (gear + €15 delivery). Returns valid:true/false and list of issues.",
            "parameters": {
                "type": "object",
                "properties": {
                    "gear_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of selected gear IDs"
                    },
                    "guest_count": {
                        "type": "integer",
                        "description": "Expected number of guests"
                    },
                    "venue_type": {
                        "type": "string",
                        "description": "Venue description (e.g., 'indoor club', 'outdoor rooftop')"
                    },
                    "max_budget_eur": {
                        "type": "number",
                        "description": "Maximum allowed budget in EUR"
                    }
                },
                "required": ["gear_ids", "guest_count", "venue_type", "max_budget_eur"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "export_gig_checklist",
            "description": "Export a Markdown checklist file containing equipment list, wiring instructions, and pre-gig checks. Call this ONLY when setup is validated (valid:true).",
            "parameters": {
                "type": "object",
                "properties": {
                    "gear_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of selected gear IDs"
                    },
                    "wiring_notes": {
                        "type": "string",
                        "description": "Step-by-step cable routing instructions"
                    },
                    "filename": {
                        "type": "string",
                        "description": "Output file path (default: 'output/gig_checklist.md')",
                        "default": "output/gig_checklist.md"
                    }
                },
                "required": ["gear_ids", "wiring_notes"]
            }
        }
    }
]


# Tool dispatcher
TOOL_FUNCTIONS = {
    "list_catalog_by_category": list_catalog_by_category,
    "check_item_details": check_item_details,
    "validate_full_setup": validate_full_setup,
    "export_gig_checklist": export_gig_checklist,
}
