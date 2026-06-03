import asyncio
import importlib.util
import uuid


def load_module_from_path(module_path: str):
    module_name = f"generated_average_{uuid.uuid4().hex}"
    spec = importlib.util.spec_from_file_location(module_name, module_path)

    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module from path: {module_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


async def run_case(case_name: str, func, input_value, expected=None, expected_exception=None):
    try:
        result = await asyncio.to_thread(func, input_value)

        if expected_exception is not None:
            return f"{case_name}: expected {expected_exception.__name__}, but no exception was raised."

        if result != expected:
            return f"{case_name}: expected {expected}, got {result}."

        return None

    except Exception as exc:
        if expected_exception is None:
            return f"{case_name}: unexpected exception {type(exc).__name__}: {exc}"

        if not isinstance(exc, expected_exception):
            return (
                f"{case_name}: expected {expected_exception.__name__}, "
                f"got {type(exc).__name__}: {exc}"
            )

        return None


async def validate_average_module(module_path: str) -> dict:
    errors = []

    try:
        module = await asyncio.to_thread(load_module_from_path, module_path)
    except Exception as exc:
        return {
            "passed": False,
            "errors": [f"Module import failed: {type(exc).__name__}: {exc}"],
        }

    if not hasattr(module, "calculate_average"):
        return {
            "passed": False,
            "errors": ["Function calculate_average(numbers) was not found."],
        }

    func = getattr(module, "calculate_average")

    cases = [
        run_case(
            case_name="average of integers",
            func=func,
            input_value=[1, 2, 3, 4],
            expected=2.5,
        ),
        run_case(
            case_name="average of floats",
            func=func,
            input_value=[1.5, 2.5, 3.5],
            expected=2.5,
        ),
        run_case(
            case_name="average of mixed numeric values",
            func=func,
            input_value=[1, 2.0, 3, 4.0],
            expected=2.5,
        ),
        run_case(
            case_name="empty list validation",
            func=func,
            input_value=[],
            expected_exception=ValueError,
        ),
        run_case(
            case_name="non-list input validation",
            func=func,
            input_value="123",
            expected_exception=TypeError,
        ),
        run_case(
            case_name="non-numeric item validation",
            func=func,
            input_value=[1, "two", 3],
            expected_exception=TypeError,
        ),
        run_case(
            case_name="boolean item validation",
            func=func,
            input_value=[True, 2, 3],
            expected_exception=TypeError,
        ),
    ]

    results = await asyncio.gather(*cases)

    for result in results:
        if result is not None:
            errors.append(result)

    return {
        "passed": len(errors) == 0,
        "errors": errors,
    }