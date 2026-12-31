#!/usr/bin/env python3
"""External temperature-controlled sampler for Stitch Creative Exploration.

Implements candidate selection from:
  "Enabling Creative Exploration for Vibe Design Agents" (arXiv:2609.15078)

Formula:
  p_hat_k = w_k / sum_j(w_j)
  q_k(tau) = (p_hat_k ** (1 / tau)) / sum_j(p_hat_j ** (1 / tau))
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path


def compute_probabilities(weights: list[float], tau: float) -> list[float]:
    if tau <= 0:
        raise ValueError(f"Temperature tau must be > 0, got {tau}")
    if not weights:
        raise ValueError("Candidate weights list cannot be empty")
    if any(w < 0 for w in weights):
        raise ValueError("All typicality weights must be nonnegative")

    total = sum(weights)
    if total <= 0:
        raise ValueError("At least one candidate must have a positive typicality weight")

    p_hat = [w / total for w in weights]
    scaled = [(p ** (1.0 / tau)) if p > 0 else 0.0 for p in p_hat]
    scaled_sum = sum(scaled)
    if scaled_sum <= 0:
        raise ValueError("Failed to compute positive scaled probabilities")
    return [s / scaled_sum for s in scaled]


def select_option(
    options: list[dict],
    tau: float,
    rng: random.Random,
    pick_tier: str | None = None,
) -> dict:
    if not options:
        raise ValueError("Options list is empty")

    weights = [float(opt.get("typicality_weight", 0.0)) for opt in options]
    probs = compute_probabilities(weights, tau)

    if pick_tier:
        matches = [
            (idx, opt)
            for idx, opt in enumerate(options)
            if str(opt.get("tier", "")).lower() == pick_tier.lower()
        ]
        if not matches:
            available = [opt.get("tier") for opt in options]
            raise ValueError(f"Tier '{pick_tier}' not found. Available: {available}")
        chosen_idx, chosen_opt = matches[0]
        selection_mode = "manual_pick"
    else:
        chosen_idx = rng.choices(range(len(options)), weights=probs, k=1)[0]
        chosen_opt = options[chosen_idx]
        selection_mode = "temperature_sampling"

    distribution = [
        {
            "tier": opt.get("tier"),
            "typicality_weight": float(opt.get("typicality_weight", 0.0)),
            "sampling_probability": round(probs[i], 4),
        }
        for i, opt in enumerate(options)
    ]

    return {
        "selection_mode": selection_mode,
        "temperature": tau,
        "distribution": distribution,
        "chosen": chosen_opt,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sample one theme option and one visual option using temperature-scaled typicality weights."
    )
    parser.add_argument("--input", required=True, help="Path to candidates.json")
    parser.add_argument("--output", help="Path to write selected.json")
    parser.add_argument(
        "--theme-temp",
        type=float,
        default=2.0,
        help="Candidate temperature for theme branch (paper offline sweet spot: 2.0)",
    )
    parser.add_argument(
        "--visual-temp",
        type=float,
        default=1.0,
        help="Candidate temperature for visual/image branch (paper offline sweet spot: 1.0)",
    )
    parser.add_argument(
        "--pick-theme",
        help="Manually pick a theme tier (Safe/Premium/Experimental) instead of random sampling",
    )
    parser.add_argument(
        "--pick-visual",
        help="Manually pick a visual tier (Safe/Premium/Experimental) instead of random sampling",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Optional random seed for reproducibility (omit when testing repeated diversity)",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: input file not found: {input_path}", file=sys.stderr)
        return 1

    data = json.loads(input_path.read_text(encoding="utf-8"))
    theme_options = data.get("theme_options", [])
    visual_options = data.get("visual_options", [])

    rng = random.Random(args.seed)

    theme_result = select_option(theme_options, args.theme_temp, rng, args.pick_theme)
    visual_result = (
        select_option(visual_options, args.visual_temp, rng, args.pick_visual)
        if visual_options
        else None
    )

    result = {
        "sampled_at": datetime.now(timezone.utc).isoformat(),
        "seed": args.seed,
        "brief_summary": data.get("brief_summary", ""),
        "theme_selection": theme_result,
        "visual_selection": visual_result,
    }

    encoded = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(encoded + "\n", encoding="utf-8")

    print(encoded)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
