"""
Automation ROI Calculator
========================
A practical tool for estimating the return on investment when automating
repetitive business processes. Helps teams decide which tasks to automate first
based on time savings, error reduction, and implementation cost.

Author: Archit Mittal (@automate-archit)
License: MIT
"""

from dataclasses import dataclass, field
from typing import Optional
import json


@dataclass
class AutomationTask:
      """Represents a single task being evaluated for automation."""
      name: str
      manual_time_minutes: float  # Time per execution (manual)
    frequency_per_month: int  # How often the task runs
    error_rate_manual: float = 0.0  # Percentage (0-100)
    error_cost_dollars: float = 0.0  # Cost per error occurrence
    automation_build_hours: float = 0.0  # One-time setup effort
    automation_maintenance_hours_monthly: float = 0.0
    hourly_labor_cost: float = 50.0  # Default $50/hr

    @property
    def monthly_manual_cost(self) -> float:
              labor = (self.manual_time_minutes / 60) * self.frequency_per_month * self.hourly_labor_cost
              errors = (self.error_rate_manual / 100) * self.frequency_per_month * self.error_cost_dollars
              return labor + errors

    @property
    def monthly_automated_cost(self) -> float:
              return self.automation_maintenance_hours_monthly * self.hourly_labor_cost

    @property
    def monthly_savings(self) -> float:
              return self.monthly_manual_cost - self.monthly_automated_cost

    @property
    def implementation_cost(self) -> float:
              return self.automation_build_hours * self.hourly_labor_cost

    @property
    def payback_months(self) -> Optional[float]:
              if self.monthly_savings <= 0:
                            return None
                        return self.implementation_cost / self.monthly_savings

    @property
    def annual_roi_percent(self) -> Optional[float]:
              if self.implementation_cost == 0:
                            return float('inf') if self.monthly_savings > 0 else None
                        annual_savings = self.monthly_savings * 12
        net_gain = annual_savings - self.implementation_cost
        return (net_gain / self.implementation_cost) * 100


def calculate_portfolio_roi(tasks: list[AutomationTask]) -> dict:
      """Calculate aggregate ROI metrics across a portfolio of automation tasks."""
    total_monthly_manual = sum(t.monthly_manual_cost for t in tasks)
    total_monthly_automated = sum(t.monthly_automated_cost for t in tasks)
    total_monthly_savings = sum(t.monthly_savings for t in tasks)
    total_implementation = sum(t.implementation_cost for t in tasks)
    total_hours_saved = sum(
              (t.manual_time_minutes / 60) * t.frequency_per_month for t in tasks
    )

    return {
              "total_tasks": len(tasks),
              "monthly_manual_cost": round(total_monthly_manual, 2),
              "monthly_automated_cost": round(total_monthly_automated, 2),
              "monthly_savings": round(total_monthly_savings, 2),
              "annual_savings": round(total_monthly_savings * 12, 2),
              "total_implementation_cost": round(total_implementation, 2),
              "portfolio_payback_months": (
                            round(total_implementation / total_monthly_savings, 1)
                            if total_monthly_savings > 0 else None
              ),
              "monthly_hours_saved": round(total_hours_saved, 1),
              "prioritized_tasks": sorted(
                            [{"name": t.name, "payback_months": t.payback_months, "monthly_savings": t.monthly_savings}
                                          for t in tasks],
                            key=lambda x: x["payback_months"] if x["payback_months"] is not None else float('inf')
              ),
    }


def print_report(tasks: list[AutomationTask]) -> None:
      """Print a formatted ROI report to stdout."""
    results = calculate_portfolio_roi(tasks)
    print("=" * 60)
    print("  AUTOMATION ROI REPORT")
    print("=" * 60)
    print(f"  Tasks evaluated:        {results['total_tasks']}")
    print(f"  Monthly manual cost:    ${results['monthly_manual_cost']:,.2f}")
    print(f"  Monthly automated cost: ${results['monthly_automated_cost']:,.2f}")
    print(f"  Monthly savings:        ${results['monthly_savings']:,.2f}")
    print(f"  Annual savings:         ${results['annual_savings']:,.2f}")
    print(f"  Implementation cost:    ${results['total_implementation_cost']:,.2f}")
    print(f"  Portfolio payback:      {results['portfolio_payback_months']} months")
    print(f"  Hours saved/month:      {results['monthly_hours_saved']}")
    print("-" * 60)
    print("  PRIORITY RANKING (fastest payback first)")
    print("-" * 60)
    for i, task in enumerate(results["prioritized_tasks"], 1):
              pb = f"{task['payback_months']:.1f} mo" if task["payback_months"] else "N/A"
        print(f"  {i}. {task['name']:<30} payback: {pb}  savings: ${task['monthly_savings']:,.2f}/mo")
    print("=" * 60)


# --- Example usage ---
if __name__ == "__main__":
      sample_tasks = [
                AutomationTask(
                              name="Invoice Processing",
                              manual_time_minutes=25,
                              frequency_per_month=200,
                              error_rate_manual=5.0,
                              error_cost_dollars=15.0,
                              automation_build_hours=40,
                              automation_maintenance_hours_monthly=2,
                ),
                AutomationTask(
                              name="Employee Onboarding Emails",
                              manual_time_minutes=45,
                              frequency_per_month=15,
                              error_rate_manual=8.0,
                              error_cost_dollars=50.0,
                              automation_build_hours=16,
                              automation_maintenance_hours_monthly=1,
                ),
                AutomationTask(
                              name="Weekly KPI Report Generation",
                              manual_time_minutes=120,
                              frequency_per_month=4,
                              error_rate_manual=3.0,
                              error_cost_dollars=200.0,
                              automation_build_hours=24,
                              automation_maintenance_hours_monthly=2,
                ),
      ]
    print_report(sample_tasks)
