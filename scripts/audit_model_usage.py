#!/usr/bin/env python3
"""
Audit Model Usage – Phase 1

Runs the full Phase 1 audit pipeline:
  1. Scan project for all LLM entry points (ProjectInventoryScanner)
  2. Build a validated UsageCatalog from the scan results
  3. Build a normalised CostSnapshot from cost_tracking data
  4. Detect redundancies and gaps
  5. Write JSON + Markdown reports to data/evaluation_framework/audit/

Usage:
    python scripts/audit_model_usage.py [--project-root PATH] [--output-dir PATH]
    python scripts/audit_model_usage.py --summary-only

Exit codes:
    0  Audit completed successfully (gaps/redundancies do not cause failure)
    1  Fatal error during audit (file permission, import failure, etc.)
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

# ──────────────────────────────────────────────────────────────
# Ensure project root is on sys.path so src.* imports work
# ──────────────────────────────────────────────────────────────
_SCRIPT_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _SCRIPT_DIR.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))


# ──────────────────────────────────────────────────────────────
# Framework imports
# ──────────────────────────────────────────────────────────────
from evaluation_framework.inventory.project_inventory import (
    ProjectInventoryScanner,
    report_to_dict,
)
from evaluation_framework.inventory.usage_catalog import UsageCatalog
from evaluation_framework.inventory.cost_snapshot import (
    CostSnapshotBuilder,
    cost_snapshot_to_dict,
)


# ══════════════════════════════════════════════════════════════
# Markdown report builder
# ══════════════════════════════════════════════════════════════

def build_markdown_report(
    inventory_dict: Dict[str, Any],
    catalog: UsageCatalog,
    cost_dict: Dict[str, Any],
) -> str:
    """Generate a human-readable Markdown audit report."""

    summary = inventory_dict["summary"]
    cost_summary = cost_dict.get("summary", {})
    catalog_stats = catalog.statistics()
    now = inventory_dict["scanned_at"]

    lines: List[str] = []
    _h = lines.append

    _h(f"# Model Evaluation Framework – Phase 1 Audit Report")
    _h(f"")
    _h(f"> Generated: {now}")
    _h(f"> Project root: `{inventory_dict['project_root']}`")
    _h(f"")

    # ── Executive summary ──────────────────────────────────────
    _h("## Executive Summary")
    _h("")
    _h(f"| Metric | Value |")
    _h(f"|--------|-------|")
    _h(f"| Total LLM entry points scanned | {summary['total_entry_points']} |")
    _h(f"| Unique models identified | {catalog_stats['unique_models']} |")
    _h(f"| Unique providers | {catalog_stats['unique_providers']} |")
    _h(f"| Complete entries (provider+model+task_type) | {catalog_stats['complete_entries']} / {catalog_stats['total_entries']} ({catalog_stats['coverage_pct']}%) |")
    _h(f"| Entries without cost tracking | {catalog_stats['entries_without_cost_tracking']} |")
    _h(f"| Redundancies detected | {summary['total_redundancies']} |")
    _h(f"| Gaps detected | {summary['total_gaps'] + len(cost_dict.get('gaps', []))} |")
    _h("")

    # ── Model usage by provider ────────────────────────────────
    _h("## Models by Provider")
    _h("")
    _h("| Provider | Entry Points |")
    _h("|----------|-------------|")
    for provider, count in sorted(summary["by_provider"].items(), key=lambda x: -x[1]):
        _h(f"| {provider} | {count} |")
    _h("")

    # ── Selection rules ────────────────────────────────────────
    _h("## Model Selection Rules")
    _h("")
    _h("| Rule | Count |")
    _h("|------|-------|")
    for rule, count in sorted(summary["by_selection_rule"].items(), key=lambda x: -x[1]):
        _h(f"| `{rule}` | {count} |")
    _h("")

    # ── Unique models ──────────────────────────────────────────
    _h("## Unique Models Discovered")
    _h("")
    _h("| Model | Provider | Cost Class | Observed Tokens | Observed Cost USD |")
    _h("|-------|----------|------------|-----------------|-------------------|")

    cost_by_model: Dict[str, Any] = {}
    for m in cost_dict.get("models", []):
        cost_by_model[m["model"]] = m

    for model in catalog.unique_models():
        providers = list({
            e.provider for e in catalog.entries
            if e.model == model and e.has_provider
        })
        provider_str = ", ".join(providers) if providers else "UNKNOWN"
        cost_entry = cost_by_model.get(model, {})
        cost_class = cost_entry.get("cost_class", "UNKNOWN")
        tokens = cost_entry.get("observed_total_tokens", 0)
        cost = cost_entry.get("observed_total_cost", 0.0)
        _h(f"| `{model}` | {provider_str} | {cost_class} | {tokens:,} | ${cost:.6f} |")
    _h("")

    # ── Agent to model mapping summary ────────────────────────
    _h("## Agent → Model Mapping (from agent_model_mapping.json)")
    _h("")
    _h("| Agent | Primary Model | Provider | Task Types | Fallbacks |")
    _h("|-------|--------------|----------|------------|-----------|")
    for ep in inventory_dict["entry_points"]:
        if (
            ep["source_file"] == "config/agent_model_mapping.json"
            and ep["selection_rule"] == "static_mapping"
        ):
            fallbacks = ", ".join(ep.get("fallback_models", [])[:2])
            if len(ep.get("fallback_models", [])) > 2:
                fallbacks += "…"
            _h(
                f"| `{ep['component']}` | `{ep['model'] or 'UNKNOWN'}` "
                f"| {ep['provider'] or 'UNKNOWN'} "
                f"| {ep['task_type'] or 'UNKNOWN'} "
                f"| {fallbacks or '—'} |"
            )
    _h("")

    # ── Redundancies ───────────────────────────────────────────
    _h("## Redundancies")
    _h("")
    if inventory_dict["redundancies"]:
        for i, r in enumerate(inventory_dict["redundancies"], 1):
            _h(f"{i}. {r}")
    else:
        _h("_No redundancies detected._")
    _h("")

    # ── Gaps ───────────────────────────────────────────────────
    _h("## Gaps")
    _h("")
    all_gaps = inventory_dict["gaps"] + cost_dict.get("gaps", [])
    if all_gaps:
        for i, g in enumerate(all_gaps, 1):
            _h(f"{i}. {g}")
    else:
        _h("_No gaps detected._")
    _h("")

    # ── Cost snapshot summary ──────────────────────────────────
    _h("## Cost Tracking Snapshot")
    _h("")
    _h(f"| Metric | Value |")
    _h(f"|--------|-------|")
    _h(f"| Total tracked cost | ${cost_dict.get('total_tracked_cost', 0.0):.6f} |")
    _h(f"| Total tracked tokens | {cost_dict.get('total_tracked_tokens', 0):,} |")
    _h(f"| Models configured | {cost_summary.get('total_models_configured', 0)} |")
    _h(f"| Free-tier models | {cost_summary.get('free_tier_models', 0)} |")
    _h(f"| Paid models | {cost_summary.get('paid_models', 0)} |")
    _h(f"| Models with recorded usage | {cost_summary.get('models_with_usage', 0)} |")
    _h(f"| Monthly token limit | {cost_dict.get('monthly_token_limit', 0):,} |")
    _h("")
    current_month = cost_dict.get("current_month_usage", {})
    _h(f"**Current month ({datetime.now().strftime('%Y-%m')}):** "
       f"{current_month.get('total_tokens', 0):,} tokens used, "
       f"${current_month.get('total_cost', 0.0):.6f} cost.")
    _h("")

    # ── Prioritisation for Phase 2 ─────────────────────────────
    _h("## Prioritisation for Phase 2")
    _h("")
    _h("Based on this audit, the following items should be addressed in Phase 2:")
    _h("")
    _h("| Priority | Issue | Action |")
    _h("|----------|-------|--------|")
    _h("| P1 | Inconsistent model naming (`qwen3-coder` vs `qwen/qwen3-coder:free`) | Standardise in model_registry.yaml |")
    _h("| P1 | Complexity routing duplicated in agent_model_mapping.json AND task_complexity_classifier.py | Consolidate under model_registry.yaml |")
    _h("| P1 | Provider field missing from most agent_model_mapping entries | Add explicit provider to each agent entry |")
    _h("| P2 | `auto` placeholder model in task_complexity_classifier.py (medium complexity) | Replace with explicit model name |")
    _h("| P2 | Model catalog in agent_model_mapping.json mislabels freellmapi models as groq provider | Fix provider taxonomy |")
    _h("| P3 | Several fallback models not individually registered in inventory | Add to model_registry.yaml |")
    _h("")

    return "\n".join(lines)


# ══════════════════════════════════════════════════════════════
# Main audit runner
# ══════════════════════════════════════════════════════════════

def run_audit(
    project_root: Path,
    output_dir: Path,
    summary_only: bool = False,
) -> Dict[str, Any]:
    """Execute the full Phase 1 audit and return the combined result dict."""

    print(f"\n{'='*60}")
    print(f"  Model Evaluation Framework – Phase 1 Audit")
    print(f"{'='*60}")
    print(f"  Project root : {project_root}")
    print(f"  Output dir   : {output_dir}")
    print()

    # Step 1 – Project inventory scan
    print("[ 1/4 ] Scanning project for LLM entry points...")
    scanner = ProjectInventoryScanner(project_root)
    inventory_report = scanner.scan()
    inventory_dict = report_to_dict(inventory_report)
    print(f"        Found {inventory_report.summary['total_entry_points']} entry points")

    # Step 2 – Usage catalog
    print("[ 2/4 ] Building usage catalog...")
    catalog = UsageCatalog.from_inventory_report(inventory_report)
    catalog_stats = catalog.statistics()
    print(
        f"        {catalog_stats['total_entries']} catalog entries, "
        f"{catalog_stats['complete_entries']} complete "
        f"({catalog_stats['coverage_pct']}%)"
    )

    # Step 3 – Cost snapshot
    print("[ 3/4 ] Building cost snapshot...")
    cost_builder = CostSnapshotBuilder(project_root=project_root)
    cost_report = cost_builder.build()
    cost_dict = cost_snapshot_to_dict(cost_report)
    print(
        f"        {cost_report.summary['total_models_configured']} models configured, "
        f"{cost_report.summary['models_with_usage']} with recorded usage"
    )

    # Step 4 – Reports
    print("[ 4/4 ] Writing reports...")
    output_dir.mkdir(parents=True, exist_ok=True)

    combined = {
        "audit_phase": "1-audit",
        "generated_at": datetime.now().isoformat(),
        "project_root": str(project_root),
        "inventory": inventory_dict,
        "catalog_statistics": catalog_stats,
        "cost_snapshot": cost_dict,
        "unique_models": catalog.unique_models(),
        "unique_providers": catalog.unique_providers(),
    }

    if not summary_only:
        json_path = output_dir / "model_audit_report.json"
        with open(json_path, "w") as f:
            json.dump(combined, f, indent=2)
        print(f"        JSON  → {json_path}")

        md_content = build_markdown_report(inventory_dict, catalog, cost_dict)
        md_path = output_dir / "model_audit_report.md"
        md_path.write_text(md_content)
        print(f"        MD    → {md_path}")

        # Also write catalog records as separate file for easy diffing
        catalog_path = output_dir / "usage_catalog.json"
        with open(catalog_path, "w") as f:
            json.dump(catalog.to_records(), f, indent=2)
        print(f"        Catalog → {catalog_path}")

    # ── Console summary ────────────────────────────────────────
    print()
    print(f"{'─'*60}")
    print(f"  AUDIT SUMMARY")
    print(f"{'─'*60}")
    print(f"  Entry points scanned  : {inventory_report.summary['total_entry_points']}")
    print(f"  Unique models         : {catalog_stats['unique_models']}")
    print(f"  Unique providers      : {catalog_stats['unique_providers']}")
    print(f"  Coverage (complete)   : {catalog_stats['coverage_pct']}%")
    print(f"  Redundancies          : {inventory_report.summary['total_redundancies']}")
    print(f"  Gaps                  : {inventory_report.summary['total_gaps'] + len(cost_dict.get('gaps', []))}")
    print(f"  Total tracked cost    : ${cost_report.total_tracked_cost:.6f}")

    if inventory_report.redundancies:
        print()
        print("  REDUNDANCIES:")
        for r in inventory_report.redundancies:
            print(f"    • {r[:100]}{'...' if len(r) > 100 else ''}")

    gaps = inventory_report.gaps + cost_dict.get("gaps", [])
    if gaps:
        print()
        print("  GAPS:")
        for g in gaps:
            print(f"    • {g[:100]}{'...' if len(g) > 100 else ''}")

    print(f"{'─'*60}")
    print("  Audit complete.")
    print()

    return combined


# ══════════════════════════════════════════════════════════════
# CLI entry point
# ══════════════════════════════════════════════════════════════

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Phase 1 Model Usage Audit – generates JSON + Markdown reports."
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        default=_PROJECT_ROOT,
        help=f"Path to project root (default: {_PROJECT_ROOT})",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=_PROJECT_ROOT / "data" / "evaluation_framework" / "audit",
        help="Directory to write audit reports into.",
    )
    parser.add_argument(
        "--summary-only",
        action="store_true",
        help="Print summary to stdout only; do not write report files.",
    )

    args = parser.parse_args()

    try:
        run_audit(
            project_root=args.project_root.resolve(),
            output_dir=args.output_dir.resolve(),
            summary_only=args.summary_only,
        )
        return 0
    except Exception as exc:
        print(f"\n[ERROR] Audit failed: {exc}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
