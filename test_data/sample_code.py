"""
Sample module for testing code search functionality.

This module contains example classes and functions to demonstrate
the code search capabilities of the system.
"""


class SampleClass:
    """A sample class for testing purposes."""

    def __init__(self, name: str):
        """Initialize the SampleClass with a name."""
        self.name = name

    def greet(self) -> str:
        """Return a greeting message."""
        return f"Hello, {self.name}!"


def sample_function(param1: int, param2: str = "default") -> bool:
    """
    A sample function that does something interesting.

    Args:
        param1: An integer parameter
        param2: A string parameter with a default value

    Returns:
        bool: True if successful, False otherwise
    """
    return len(param2) > param1


class DataProcessor:
    """Process data with various operations."""

    def process_data(self, data: list[dict]) -> list[dict]:
        """
        Process a list of dictionaries.

        Args:
            data: List of dictionaries to process

        Returns:
            Processed list of dictionaries
        """
        return [self._process_item(item) for item in data]

    def _process_item(self, item: dict) -> dict:
        """Process a single dictionary item (private method)."""
        return {k.upper(): str(v) for k, v in item.items()}


class DatabaseConnection:
    """Context manager for database connections."""

    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self.connection = None

    def __enter__(self):
        """Open the database connection."""
        print(f"Connecting to {self.connection_string}")
        self.connection = {
            "status": "connected",
            "connection_string": self.connection_string,
        }
        return self.connection

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Close the database connection."""
        if self.connection:
            print("Closing database connection")
            self.connection["status"] = "disconnected"


def safe_divide(a: float, b: float) -> float:
    """
    Safely divide two numbers with error handling.

    Args:
        a: Numerator
        b: Denominator

    Returns:
        float: The result of a divided by b

    Raises:
        ValueError: If b is zero
    """
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b
