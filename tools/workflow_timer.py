#!/usr/bin/env python3
"""
Workflow Timer - Measure and benchmark manual business processes.

Times individual steps of a workflow so you can identify bottlenecks
and quantify time savings after automation.

Usage:
    python workflow_timer.py "Invoice Processing"
    python workflow_timer.py "Employee Onboarding" --steps 8

Author: Archit Mittal (@automate_archit)
"""

import argparse
import json
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import List, Optional


@dataclass
class Step:
    name: str
    duration_seconds: float = 0.0
    notes: str = ""

    @property
    def duration_formatted(self) -> str:
        mins, secs = divmod(self.duration_seconds, 60)
        return f"{int(mins)}m {secs:.1f}s"


@dataclass
class WorkflowRun:
    workflow_name: str
    started_at: str = ""
    completed_at: str = ""
    steps: List[Step] = field(default_factory=list)

    @property
    def total_seconds(self) -> float:
        return sum(s.duration_seconds for s in self.steps)

    @property
    def total_formatted(self) -> str:
        mins, secs = divmod(self.total_seconds, 60)
        if mins >= 60:
            hours, mins = divmod(mins, 60)
            return f"{int(hours)}h {int(mins)}m {secs:.0f}s"
        return f"{int(mins)}m {secs:.1f}s"

    @property
    def bottleneck(self) -> Optional[Step]:
        return max(self.steps, key=lambda s: s.duration_seconds) if self.steps else None

    def summary(self) -> dict:
        return {
            "workflow": self.workflow_name,
            "total_time": self.total_formatted,
            "total_seconds": round(self.total_seconds, 2),
            "step_count": len(self.steps),
            "bottleneck": self.bottleneck.name if self.bottleneck else None,
            "bottleneck_pct": round(
                (self.bottleneck.duration_seconds / self.total_seconds) * 100, 1
            ) if self.bottleneck and self.total_seconds > 0 else 0,
            "steps": [
                {"name": s.name, "duration": s.duration_formatted, "seconds": round(s.duration_seconds, 2)}
                for s in self.steps
            ],
        }


def run_timer(workflow_name: str, num_steps: Optional[int] = None) -> WorkflowRun:
    run = WorkflowRun(
        workflow_name=workflow_name,
        started_at=datetime.now().isoformat(),
    )

    print(f"\nWorkflow: {workflow_name}")
    print("=" * 40)
    print("Press ENTER to start each step, then ENTER again to stop it.")
    print("Type 'done' to finish early.\n")

    step_num = 0
    while True:
        step_num += 1
        if num_steps and step_num > num_steps:
            break

        step_name = input(f"Step {step_num} name (or 'done'): ").strip()
        if step_name.lower() == "done":
            break

        input(f"  Press ENTER to start timing '{step_name}'...")
        start = time.monotonic()
        input(f"  Timing... press ENTER when done.")
        elapsed = time.monotonic() - start

        notes = input(f"  Notes (optional): ").strip()
        step = Step(name=step_name, duration_seconds=elapsed, notes=notes)
        run.steps.append(step)
        print(f"  Recorded: {step.duration_formatted}\n")

    run.completed_at = datetime.now().isoformat()
    return run


def print_report(run: WorkflowRun) -> None:
    s = run.summary()
    print("\n" + "=" * 50)
    print(f"  WORKFLOW TIMING REPORT: {s['workflow']}")
    print("=" * 50)
    for i, step in enumerate(s["steps"], 1):
        pct = (step["seconds"] / s["total_seconds"]) * 100 if s["total_seconds"] else 0
        bar = "#" * int(pct / 2)
        print(f"  {i}. {step['name']:.<30} {step['duration']:>10}  ({pct:.0f}%) {bar}")
    print("-" * 50)
    print(f"  Total time:      {s['total_time']}")
    print(f"  Bottleneck:      {s['bottleneck']} ({s['bottleneck_pct']}% of total)")
    print("=" * 50 + "\n")


def save_run(run: WorkflowRun, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = run.workflow_name.lower().replace(" ", "_")
    path = output_dir / f"{safe_name}_{ts}.json"
    with open(path, "w") as f:
        json.dump(run.summary(), f, indent=2)
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Time workflow steps to find bottlenecks.")
    parser.add_argument("workflow", help="Name of the workflow to time")
    parser.add_argument("--steps", type=int, help="Expected number of steps")
    parser.add_argument("--output", type=Path, default=Path("./timing_results"))
    parser.add_argument("--json", action="store_true", help="Output JSON only")
    args = parser.parse_args()

    run = run_timer(args.workflow, num_steps=args.steps)

    if args.json:
        print(json.dumps(run.summary(), indent=2))
    else:
        print_report(run)
        path = save_run(run, args.output)
        print(f"Results saved to {path}")


if __name__ == "__main__":
    main()
