"""Fixture checks only. No change to the host's supply, sleep settings or processes."""
import ast
import unittest
from pathlib import Path
from types import SimpleNamespace
from replay_power import PowerGate


class TestReplayPower(unittest.TestCase):
    def setUp(self):
        self.battery = SimpleNamespace(power_plugged=True,percent=14)
        self.now = 0
        self.gate = PowerGate(lambda:self.battery,lambda:self.now)

    def test_ac_required(self):
        self.battery.power_plugged = False
        self.assertFalse(self.gate.ready())
        self.battery = None
        self.now = 3600
        self.assertFalse(self.gate.ready())

    def test_ac_loss_and_recovery(self):
        self.assertFalse(self.gate.ready())
        self.now=45
        self.assertTrue(self.gate.ready())
        self.battery.power_plugged=False
        self.assertFalse(self.gate.ready())
        self.battery.power_plugged=True
        self.now=50
        self.assertFalse(self.gate.ready())
        self.now=94
        self.assertFalse(self.gate.ready())
        self.now=95
        self.assertTrue(self.gate.ready())

    def test_charge_floor_and_drain(self):
        self.battery.percent=9
        self.assertFalse(self.gate.ready())
        self.now=60
        self.assertFalse(self.gate.ready())
        self.battery.percent=14
        self.assertFalse(self.gate.ready())
        self.now=105
        self.assertTrue(self.gate.ready())
        self.battery.percent=11
        self.assertFalse(self.gate.ready())
        self.now=145
        self.battery.percent=10
        self.assertFalse(self.gate.ready())
        self.now=185
        self.assertFalse(self.gate.ready())
        self.now=191
        self.assertTrue(self.gate.ready())

    def test_cannot_read(self):
        def error():
            raise OSError
        self.assertFalse(PowerGate(error).ready())

    def test_recovery_bootstrap(self):
        base=Path(__file__).parent
        src=(base/'drive.py').read_text('utf8')
        for file in ['worker','recovery','drive','power_guard']:
            compile((base/(file+'.py')).read_text('utf8'),file+'.py','exec')
        self.assertNotIn('SetThreadExecutionState',src)
        tree=ast.parse(src)
        imports=set()
        for step in tree.body:
            if isinstance(step,ast.Assign) and isinstance(step.targets[0],ast.Name) and step.targets[0].id=='inventory':break
            if isinstance(step,ast.ImportFrom):
                imports.update(k.name for k in step.names)
        self.assertIn('PowerGate',imports)
        self.assertIn('replay_power.py',src)

if __name__=='__main__':
    unittest.main()
