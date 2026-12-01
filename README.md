# DJ Gear & Gig Setup Planner

**AI-powered tool-calling agent** that helps DJs assemble, verify, and wire up the exact equipment needed for a gig based on venue size, guest count, existing gear, and budget.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER REQUEST                             │
│  "100-guest rooftop party in Berlin, budget €350"               │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   AGENT LOOP (src/agent.py)                     │
│  • Groq API: openai/gpt-oss-120b                                │
│  • parallel_tool_calls=False                                    │
│  • Max 15 iterations with full message history                  │
│  • Rate limit protection (sleep 1s between calls)               │
└────────────┬────────────────────────────────────────────────────┘
             │
             ├──► TOOL: search_dj_gear(category, max_price_eur)
             ├──► TOOL: check_gear_availability(gear_id)
             ├──► TOOL: validate_wiring_and_capacity(gear_ids, guest_count, venue_type)
             ├──► TOOL: calculate_gig_budget(gear_ids, max_budget_eur)
             └──► TOOL: export_gig_checklist(gear_ids, wiring_notes, filename)
             │
             ▼
┌─────────────────────────────────────────────────────────────────┐
│              CATALOG DATABASE (src/catalog.py)                  │
│  • ~20 curated items (controllers, speakers, subs, mixers, etc.)│
│  • Built-in edge cases:                                         │
│    - Popular items OUT OF STOCK (Pioneer XDJ-RX3, RCF ART 735) │
│    - Entry-level controller with RCA-only outputs               │
│    - PA speakers with XLR-only inputs                           │
│    - RCA-to-XLR adapters/mixers for port mismatches             │
└────────────┬────────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────────┐
│          STRUCTURED OUTPUT (src/schemas.py)                     │
│  DJGigSetupPlan (Pydantic):                                     │
│   • gig_title, venue_summary                                    │
│   • total_cost_eur, total_power_watts                           │
│   • selected_gear[] (with role, model, price, specs)            │
│   • wiring_diagram_notes (step-by-step cable routing)           │
│   • checklist_file_path                                         │
│   • replanning_notes (edge case resolutions)                    │
└────────────┬────────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    OUTPUT & TRACES                              │
│  • Rich terminal: tables, panels, iteration logs                │
│  • traces/run_YYYYMMDD_HHMMSS.json (full conversation)          │
│  • output/gig_checklist.md (DJ setup guide)                     │
└─────────────────────────────────────────────────────────────────┘
```

---

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Key

```bash
cp .env.example .env
# Edit .env and add your Groq API key:
# GROQ_API_KEY=your_actual_key_here
```

### 3. Run Agent

```bash
python main.py "<your gig request>"
```

---

## Example Commands

### Test 1: Budget-Constrained Indoor Gig
```bash
python main.py "Small indoor club gig for 80 guests in Amsterdam, budget €250. I already have a laptop and headphones."
```

**Expected Behavior:**
- Agent searches for entry-level controller (DDJ-FLX4 with RCA outputs)
- Finds speakers that only accept XLR inputs (QSC K12.2 or EV ZLX-15P)
- **Detects port mismatch** and adds RCA-to-XLR cable pack or mixer
- Validates budget (€250) and capacity (80 guests, indoor = standard power)
- Exports checklist to `output/gig_checklist.md`

---

### Test 2: Large Outdoor Event with Stock Shortages
```bash
python main.py "Rooftop terrace party for 200 guests in Berlin, budget €500. Need full pro setup with subwoofer."
```

**Expected Behavior:**
- Agent tries to select Pioneer XDJ-RX3 (popular controller) → **OUT OF STOCK**
- **Replans** with Denon Prime 4 or DDJ-800
- Tries RCF ART 735 speakers → **OUT OF STOCK**
- **Replans** with QSC K12.2 pair
- Validates outdoor venue → **+30% power requirement applied**
- Adds subwoofer (QSC KSub or EV EKX-18SP) to meet power needs
- Includes speaker stands, DJ booth, power strip, cable management
- Budget validation may require downgrading to stay under €500

---

## Key Features

✅ **Explicit Agent Loop** — Full `while` loop with no message pruning (keeps tool context)  
✅ **Built-In Edge Cases** — Out-of-stock items, port mismatches (RCA vs XLR), outdoor power requirements  
✅ **5 Deterministic Tools** — Search, check availability, validate wiring/capacity, calculate budget, export checklist  
✅ **Pydantic Validation** — Strict JSON output schema with replanning notes  
✅ **Rich Terminal Output** — Iteration logs, formatted tables, color-coded panels  
✅ **Full Trace Logging** — Every run saved to `traces/` (Git-tracked for analysis)  
✅ **Realistic Catalog** — 20 items with accurate specs (power, I/O ports, rental prices, stock status)

---

## Project Structure

```
dj-setlist-architect/
├── .env.example           # Groq API key template
├── .gitignore             # Excludes .env, .venv, output/*.md (keeps traces/)
├── pyproject.toml         # Python 3.10+ with groq, pydantic, dotenv, rich
├── requirements.txt       # Pinned dependencies
├── README.md              # This file
├── main.py                # CLI entry point
├── src/
│   ├── __init__.py
│   ├── catalog.py         # ~20 items with edge cases (out-of-stock, port mismatches)
│   ├── schemas.py         # Pydantic DJGigSetupPlan schema
│   ├── tools.py           # 5 tool functions + JSON schemas
│   └── agent.py           # Explicit agent loop (max 15 iterations, full history)
├── output/                # Generated checklists (*.md files excluded from Git)
└── traces/                # Full JSON logs (Git-tracked for analysis)
```

---

## Dependencies

- **groq** ≥0.9.0 — Official Groq SDK
- **pydantic** ≥2.0.0 — Structured output validation
- **python-dotenv** ≥1.0.0 — Environment variable loading
- **rich** ≥13.0.0 — Terminal formatting and tables

---

## License

MIT
