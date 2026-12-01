import unittest
from vanthex_lab.control_plane import LabCommand, VirtualCommandPlane
from vanthex_lab.engine import SimulationEngine
from vanthex_lab.model import HostStatus, SimulationConfig
from vanthex_lab.profiles import get_profile

class ControlPlaneTests(unittest.TestCase):
    def setUp(self):
        self.engine = SimulationEngine(SimulationConfig(host_count=6, steps=2, seed=4))
        self.control = VirtualCommandPlane(self.engine)

    def test_status_reads_virtual_node(self):
        result = self.control.dispatch(LabCommand.STATUS, "node-000")
        self.assertTrue(result.ok)
        self.assertEqual(result.data["status"], "clean")

    def test_isolate_and_release_only_change_virtual_node(self):
        self.assertTrue(self.control.dispatch("isolate", "node-001").ok)
        self.assertEqual(self.engine.hosts["node-001"].status, HostStatus.QUARANTINED)
        self.assertTrue(self.control.dispatch("release", "node-001").ok)
        self.assertEqual(self.engine.hosts["node-001"].status, HostStatus.CLEAN)

    def test_unknown_node_is_rejected(self):
        result = self.control.dispatch("isolate", "phone-real")
        self.assertFalse(result.ok)
        self.assertEqual(result.message, "unknown virtual node")

    def test_broadcast_targets_only_virtual_nodes(self):
        results = self.control.broadcast("scan")
        self.assertEqual(len(results), 6)
        self.assertTrue(all(result.ok for result in results))

    def test_profiles_are_abstract_and_bounded(self):
        profile = get_profile("worm-like")
        self.assertGreaterEqual(profile.spread_probability, 0)
        self.assertLessEqual(profile.spread_probability, 1)
        with self.assertRaises(ValueError):
            get_profile("unknown")

if __name__ == "__main__":
    unittest.main()
