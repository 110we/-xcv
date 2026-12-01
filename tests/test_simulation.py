import unittest

from vanthex_lab.detector import score_host
from vanthex_lab.engine import SimulationEngine
from vanthex_lab.model import HostStatus, SimulationConfig, VirtualHost


class DetectorTests(unittest.TestCase):
    def test_detects_synthetic_burst_and_autorun_indicator(self):
        host = VirtualHost("node-test", status=HostStatus.INFECTED,
                           synthetic_file_changes=5, synthetic_autorun_events=1)
        score, reasons = score_host(host, neighbor_count=2)
        self.assertEqual(score, 5)
        self.assertEqual(len(reasons), 2)


class EngineTests(unittest.TestCase):
    def test_seeded_runs_are_reproducible(self):
        config = SimulationConfig(host_count=10, steps=5, seed=123)
        first = SimulationEngine(config).run().to_dict()
        second = SimulationEngine(config).run().to_dict()
        self.assertEqual(first, second)

    def test_only_virtual_host_states_change(self):
        report = SimulationEngine(SimulationConfig(host_count=8, steps=3, seed=2)).run()
        self.assertEqual(len(report.hosts), 8)
        self.assertTrue(all(row["status"] in {"clean", "infected", "quarantined"} for row in report.hosts))

    def test_invalid_config_rejected(self):
        with self.assertRaises(ValueError):
            SimulationEngine(SimulationConfig(host_count=1))


if __name__ == "__main__":
    unittest.main()
