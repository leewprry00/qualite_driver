import json
import importlib.util
import sys


def load_module(path: str):
    spec = importlib.util.spec_from_file_location("tested_module", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_tests(module_path: str, tests_path: str):
    module = load_module(module_path)
    with open(tests_path, encoding="utf-8") as f:
        data = json.load(f)

    results = []
    for t in data["tests"]:
        name = t["name"]
        func_name = t["function"]
        args = t.get("args", [])
        expected = t["expected"]

        try:
            func = getattr(module, func_name)
            actual = func(*args)
            if actual == expected:
                results.append((name, True, f"OK: {actual}"))
            else:
                results.append((name, False, f"Ожидалось {expected}, получено {actual}"))
        except Exception as e:
            results.append((name, False, f"Исключение: {e}"))

    return results


def print_report(results):
    print("=" * 50)
    print("РЕЗУЛЬТАТЫ ТЕСТОВ")
    print("=" * 50)
    for name, ok, msg in results:
        status = "Успех" if ok else "Ошибка"
        print(f"[{status}] {name}: {msg}")
    passed = sum(1 for _, ok, _ in results if ok)
    print("-" * 50)
    print(f"Пройдено: {passed} из {len(results)}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Использование: python driver.py <module.py> <tests.json>")
        sys.exit(1)
    res = run_tests(sys.argv[1], sys.argv[2])
    print_report(res)
