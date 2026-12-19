"""Suite de tests Sprint 3 — 4 Scenarios Chaos Engineering & Resilience Cloud/ML/DL (CLIA-28/29)."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_module(rel_path: str, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, ROOT / rel_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestChaosEngineeringAllFourScenarios(unittest.TestCase):
    def test_all_four_chaos_scenarios_pass(self) -> None:
        chaos = load_module("tests/chaos/run_all_scenarios.py", "test_chaos_suite")
        report = chaos.run_all_chaos_scenarios()
        self.assertEqual(report["total_scenarios"], 4)
        self.assertTrue(report["all_passed"], f"Failed scenarios: {report}")


if __name__ == "__main__":
    unittest.main()
