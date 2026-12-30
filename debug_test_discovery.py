import sys
from pathlib import Path


def find_test_files(path):
    path = Path(path)
    test_files = []
    print(f"\n🔍 Searching in: {path.absolute()}")
    if path.is_file():
        print(f"Found file: {path}")
        return [str(path)]
    test_patterns = ["test_*.py", "*_test.py"]
    if path.is_dir():
        print(f"Directory contents: {[p.name for p in path.iterdir()]}")
        for pattern in test_patterns:
            matches = list(path.rglob(pattern))
            print(f"Found with {pattern}: {[str(p) for p in matches]}")
            test_files.extend([str(p) for p in matches])
    else:
        matches = list(path.parent.glob(path.name))
        print(f"Pattern matches: {[str(p) for p in matches]}")
        test_files.extend([str(p) for p in matches])
    seen = set()
    unique_files = [f for f in test_files if not (f in seen or seen.add(f))]
    print(f"\nFinal test files: {unique_files}")
    return unique_files


if __name__ == "__main__":
    search_path = sys.argv[1] if len(sys.argv) > 1 else "tests/"
    print(f"🔍 Starting test discovery in: {search_path}")
    test_files = find_test_files(search_path)
    print(f"\n🎯 Found {len(test_files)} test files")
    for i, f in enumerate(test_files, 1):
        print(f"{i}. {f}")
