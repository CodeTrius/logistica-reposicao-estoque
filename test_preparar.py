import unittest
from preparar import simulate

class SimulationTests(unittest.TestCase):
    def test_rejects_invalid_inputs(self):
        for demand, rate, lead in [([],1,7), ([1,1],1,0), ([1,-1],1,7), ([1,0.5],1,7), ([1],float('nan'),7), ([1],-1,7), ([1],1,1.5)]:
            with self.subTest(demand=demand, rate=rate, lead=lead), self.assertRaises(ValueError):
                simulate(demand,rate,lead,False)

    def test_preserves_valid_case(self):
        self.assertEqual(simulate([1,1],1,7,False),(0,0,12.5))
