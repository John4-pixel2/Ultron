import argparse

from waechter import Waechter


def main():
    parser = argparse.ArgumentParser(description="Wächter - AI Development Assistant")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    test_parser = subparsers.add_parser("test", help="Run tests")
    test_parser.add_argument(
        "path", nargs="?", default=".", help="Path to test directory or file"
    )
    fix_parser = subparsers.add_parser("fix", help="Fix failing tests")
    fix_parser.add_argument(
        "path", nargs="?", default=".", help="Path to test directory or file"
    )
    gen_parser = subparsers.add_parser("gen", help="Generate code")
    gen_parser.add_argument("prompt", help="Description of what to generate")
    gen_parser.add_argument("-o", "--output", help="Output file path")
    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return
    waechter = Waechter()
    if args.command == "test":
        print(f"Running tests in {args.path}")
        waechter.run_tests(args.path)
    elif args.command == "fix":
        print(f"Fixing tests in {args.path}")
        waechter.fix_failing_tests(args.path)
    elif args.command == "gen":
        print(f"Generating code: {args.prompt}")
        result = waechter.generate_code(args.prompt)
        if args.output:
            with open(args.output, "w") as f:
                f.write(result)
            print(f"Code written to {args.output}")
        else:
            print(result)


if __name__ == "__main__":
    main()
