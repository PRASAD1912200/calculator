"""Basic calculator operations and command-line interface."""

import argparse


def add(first: float, second: float) -> float:
    """Return the sum of two numbers."""
    return first + second


def subtract(first: float, second: float) -> float:
    """Return the result of subtracting second from first."""
    return first - second


def multiply(first: float, second: float) -> float:
    """Return the product of two numbers."""
    return first * second


def divide(first: float, second: float) -> float:
    """Divide first by second."""
    if second == 0:
        raise ValueError("Cannot divide by zero")
    return first / second


def main() -> None:
    """Run the calculator command-line interface."""
    parser = argparse.ArgumentParser(description="Perform a basic calculation")
    parser.add_argument("first", type=float)
    parser.add_argument(
        "operation",
        choices=["add", "subtract", "multiply", "divide"],
    )
    parser.add_argument("second", type=float)
    args = parser.parse_args()

    operations = {
        "add": add,
        "subtract": subtract,
        "multiply": multiply,
        "divide": divide,
    }

    try:
        print(operations[args.operation](args.first, args.second))
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
