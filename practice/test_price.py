import unittest
from price import total
class T(unittest.TestCase):
    def test_none(self): self.assertEqual(total([10, 5.5], 0), 15.5)
    def test_ten_percent(self): self.assertEqual(total([100], 10), 90.0)
if __name__ == "__main__": unittest.main()
