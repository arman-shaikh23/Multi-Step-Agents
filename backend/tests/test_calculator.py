"""Calculator tool unit tests."""

from app.tools.calculator import execute_calculator


class TestCalculator:
    def test_add(self):
        assert execute_calculator({"operation": "add", "a": 5, "b": 3}) == "8"

    def test_subtract(self):
        assert execute_calculator({"operation": "subtract", "a": 10, "b": 4}) == "6"

    def test_multiply(self):
        assert execute_calculator({"operation": "multiply", "a": 6, "b": 7}) == "42"

    def test_divide(self):
        assert execute_calculator({"operation": "divide", "a": 20, "b": 4}) == "5"

    def test_divide_by_zero(self):
        result = execute_calculator({"operation": "divide", "a": 10, "b": 0})
        assert "Error" in result

    def test_percentage(self):
        result = execute_calculator({"operation": "percentage", "a": 4500, "b": 15})
        assert result == "675"

    def test_power(self):
        assert execute_calculator({"operation": "power", "a": 2, "b": 10}) == "1024"

    def test_sqrt(self):
        assert execute_calculator({"operation": "sqrt", "a": 16}) == "4"

    def test_evaluate(self):
        assert execute_calculator({"operation": "evaluate", "expression": "2 + 3 * 4"}) == "14"
