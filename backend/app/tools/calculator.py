"""Calculator tool with safe expression evaluation."""

import ast
import math
import operator
import re
import time
from typing import Any, Dict

from app.logging_config import get_logger

logger = get_logger("agent")

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}

CALCULATOR_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "calculator",
        "description": (
            "Perform mathematical calculations including add, subtract, multiply, "
            "divide, percentage, power, and square root operations."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": [
                        "add", "subtract", "multiply", "divide",
                        "percentage", "power", "sqrt", "evaluate",
                    ],
                    "description": "The mathematical operation to perform",
                },
                "a": {"type": "number", "description": "First operand"},
                "b": {"type": "number", "description": "Second operand (not needed for sqrt)"},
                "expression": {
                    "type": "string",
                    "description": "Math expression for evaluate operation",
                },
            },
            "required": ["operation"],
        },
    },
}


def _safe_eval(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in OPERATORS:
            raise ValueError(f"Unsupported operator: {op_type}")
        return OPERATORS[op_type](_safe_eval(node.left), _safe_eval(node.right))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return OPERATORS[ast.USub](_safe_eval(node.operand))
    raise ValueError(f"Unsupported expression node: {type(node)}")


def execute_calculator(params: Dict[str, Any]) -> str:
    """Execute calculator tool and return result as string."""
    start = time.perf_counter()
    operation = params.get("operation", "evaluate")
    a = params.get("a")
    b = params.get("b")
    expression = params.get("expression", "")

    try:
        if operation == "add":
            result = float(a) + float(b)
        elif operation == "subtract":
            result = float(a) - float(b)
        elif operation == "multiply":
            result = float(a) * float(b)
        elif operation == "divide":
            if float(b) == 0:
                return "Error: Division by zero"
            result = float(a) / float(b)
        elif operation == "percentage":
            result = float(a) * float(b) / 100.0
        elif operation == "power":
            result = float(a) ** float(b)
        elif operation == "sqrt":
            if float(a) < 0:
                return "Error: Cannot take square root of negative number"
            result = math.sqrt(float(a))
        elif operation == "evaluate":
            expr = expression.strip()
            if not expr:
                return "Error: No expression provided"
            expr = re.sub(r"[^0-9+\-*/().%\s]", "", expr)
            expr = expr.replace("%", "/100*")
            tree = ast.parse(expr, mode="eval")
            result = _safe_eval(tree.body)
        else:
            return f"Error: Unknown operation '{operation}'"

        duration = (time.perf_counter() - start) * 1000
        logger.info("Calculator: op=%s result=%s (%.1fms)", operation, result, duration)
        if isinstance(result, float) and result == int(result):
            return str(int(result))
        return str(round(result, 6))

    except Exception as exc:
        logger.error("Calculator error: %s", exc)
        return f"Error: {exc}"
