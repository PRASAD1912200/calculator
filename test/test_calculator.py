import unittest
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from SRC.calculator import add, divide, multiply, subtract


class CalculatorTests(unittest.TestCase):
    def test_add(self) -> None:
        self.assertEqual(add(10, 5), 15)

    def test_subtract(self) -> None:
        self.assertEqual(subtract(10, 5), 5)

    def test_multiply(self) -> None:
        self.assertEqual(multiply(10, 5), 50)

    def test_divide(self) -> None:
        self.assertEqual(divide(10, 5), 2)

    def test_divide_by_zero(self) -> None:
        with self.assertRaisesRegex(ValueError, "Cannot divide by zero"):
            divide(10, 0)


if __name__ == "__main__":
    unittest.main()
