"""Explicit agent loop with streamlined tools for 4-6 iteration convergence."""

import json
import time
from groq import Groq
from src.tools import TOOL_SCHEMAS, TOOL_FUNCTIONS
from src.schemas import DJGigSetupPlan
from src.catalog import get_catalog


# Build catalog lookup map
CATALOG_MAP = {item["id"]: item for item in get_catalog()}


SYSTEM_PROMPT = """You are a professional DJ equipment planning assistant. Your goal is to build a complete, validated gig setup in 4-6 iterations.

**EXACT 4-STEP WORKFLOW:**
1. Call `list_catalog_by_category(category="all")` FIRST to see all ~20 items at once (controllers, speakers, subs, mixers, cables, accessories).
2. Pick appropriate gear based on guest count, venue type, and budget. Build a complete list of gear_ids.
3. Call `validate_full_setup(gear_ids, guest_count, venue_type, max_budget_eur)` to check EVERYTHING at once (stock, RCA/XLR ports, power/capacity, budget).
4. If `valid: false`, read the `issues` list and fix problems (replace out-of-stock items, add RCA-to-XLR cable pack for port mismatches, adjust for budget). Then call `validate_full_setup` again.
5. Once `valid: true`, immediately call `export_gig_checklist(gear_ids, wiring_notes)` and output the final JSON. DO NOT explore alternatives after validation passes.

**Critical Rules:**
- Controllers with RCA-only outputs (e.g., Pioneer DDJ-FLX4) need an RCA-to-XLR cable pack or mixer to connect to XLR-only speakers (e.g., QSC K12.2).
- Outdoor/rooftop venues require 30% more power than indoor venues.
- Always include: speaker stands, DJ booth table, power strip, cable management.
- Some items are out of stock (Pioneer XDJ-RX3, RCF ART 735) — `validate_full_setup` will flag these in the `issues` list.

**Output Format:**
When `validate_full_setup` returns `valid: true`, immediately respond with ONLY a JSON object (no markdown, no code fences):
{
  "gig_title": "string",
  "venue_summary": "string",
  "total_cost_eur": float,
  "total_power_watts": int,
  "selected_gear": [
    {
      "gear_id": "string",
      "name": "string",
      "role": "string",
      "model": "string",
      "rental_price_eur": float,
      "specs": "string",
      "rental_url": "string"
    }
  ],
  "wiring_diagram_notes": "string (step-by-step cable routing)",
  "checklist_file_path": "string",
  "replanning_notes": "string (explain any stock/port/budget issues resolved)"
}
"""


def run_agent(user_request: str, groq_api_key: str, max_iterations: int = 10) -> dict:
    """
    Run the explicit agent loop with Groq tool calling.

    Args:
        user_request: User's gig planning request
        groq_api_key: Groq API key
        max_iterations: Maximum agent loop iterations (default 10)

    Returns:
        dict containing final_plan (DJGigSetupPlan) and conversation_log
    """
    client = Groq(api_key=groq_api_key)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_request}
    ]

    conversation_log = []
    final_plan = None

    for iteration in range(1, max_iterations + 1):
        print(f"\n[Agent Loop] Iteration {iteration}/{max_iterations}")

        # Force JSON output if iteration >= 7
        force_json = iteration >= 7

        try:
            # Call Groq API with tools
            response = client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=messages,
                tools=TOOL_SCHEMAS if not force_json else None,
                tool_choice="auto" if not force_json else None,
                parallel_tool_calls=False,
                temperature=0.1,
                max_tokens=4096
            )

            assistant_message = response.choices[0].message
            finish_reason = response.choices[0].finish_reason

            # Log response
            conversation_log.append({
                "iteration": iteration,
                "role": "assistant",
                "content": assistant_message.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                    for tc in (assistant_message.tool_calls or [])
                ],
                "finish_reason": finish_reason,
                "force_json": force_json
            })

            # Check if assistant wants to call tools
            if assistant_message.tool_calls and not force_json:
                # Add assistant message to history
                messages.append({
                    "role": "assistant",
                    "content": assistant_message.content or "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in assistant_message.tool_calls
                    ]
                })

                # Execute each tool call
                for tool_call in assistant_message.tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)

                    print(f"  → Calling {function_name}({function_args})")

                    # Execute function
                    if function_name in TOOL_FUNCTIONS:
                        result = TOOL_FUNCTIONS[function_name](**function_args)
                        result_str = json.dumps(result, ensure_ascii=False)

                        print(f"  ← Result: {result_str[:200]}...")

                        # Add tool result to messages
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": result_str
                        })

                        conversation_log.append({
                            "iteration": iteration,
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "function_name": function_name,
                            "arguments": function_args,
                            "result": result
                        })
                    else:
                        error_msg = f"Unknown function: {function_name}"
                        print(f"  ✗ {error_msg}")
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps({"error": error_msg})
                        })

                # Rate limit protection
                time.sleep(1)
                continue

            # Check if assistant returned final JSON
            if assistant_message.content and finish_reason == "stop":
                content = assistant_message.content.strip()

                # Try to parse JSON (handle potential markdown code fences)
                json_str = content
                if content.startswith("```"):
                    # Extract JSON from code fence
                    lines = content.split("\n")
                    json_str = "\n".join(lines[1:-1]) if len(lines) > 2 else content

                try:
                    plan_dict = json.loads(json_str)

                    # Fallback: auto-populate missing rental_url from catalog
                    if "selected_gear" in plan_dict:
                        for item in plan_dict["selected_gear"]:
                            if "rental_url" not in item and "gear_id" in item:
                                gear_id = item["gear_id"]
                                if gear_id in CATALOG_MAP:
                                    item["rental_url"] = CATALOG_MAP[gear_id]["rental_url"]
                                    print(f"  → Auto-populated rental_url for {gear_id}")

                    final_plan = DJGigSetupPlan(**plan_dict)
                    print(f"\n✓ Valid plan received after {iteration} iterations.")
                    break
                except (json.JSONDecodeError, ValueError) as e:
                    print(f"  ⚠ Could not parse JSON: {e}")
                    # Ask assistant to retry with proper JSON
                    messages.append({
                        "role": "user",
                        "content": "Please respond with ONLY the JSON object (no markdown code fences, no extra text)."
                    })
                    time.sleep(1)
                    continue

            # If iteration >= 7 and no valid JSON yet, force it
            if force_json and finish_reason == "stop":
                print("  ⚠ Iteration >= 7: forcing JSON output")
                messages.append({
                    "role": "user",
                    "content": "Output the final DJGigSetupPlan JSON right now using the validated gear from the last validate_full_setup call."
                })
                time.sleep(1)
                continue

            # If we reach here without tool calls or valid JSON, something is off
            if finish_reason == "stop":
                print("  ⚠ Agent stopped without returning valid JSON or tool calls.")
                messages.append({
                    "role": "user",
                    "content": "Please continue and complete the gig setup plan. Return the final JSON when ready."
                })
                time.sleep(1)
                continue

        except Exception as e:
            print(f"  ✗ Error in iteration {iteration}: {e}")
            conversation_log.append({
                "iteration": iteration,
                "error": str(e)
            })

            # Retry with exponential backoff for rate limits
            if "rate_limit" in str(e).lower() or "429" in str(e):
                wait_time = min(2 ** iteration, 32)
                print(f"  ⏳ Rate limit hit. Waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                time.sleep(2)

    if not final_plan:
        raise RuntimeError(f"Agent did not return a valid plan after {max_iterations} iterations.")

    return {
        "final_plan": final_plan,
        "conversation_log": conversation_log,
        "total_iterations": iteration
    }
