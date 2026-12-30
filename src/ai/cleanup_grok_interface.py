"""
This script cleans up the grok_interface.py file by removing duplicate method implementations.
"""


def clean_grok_interface():
    input_file = "/Users/johannesschreiber/PycharmProjects/PythonProject10/src/ai/grok_interface.py"
    backup_file = input_file + ".backup"
    with open(input_file, "r") as f_in, open(backup_file, "w") as f_out:
        f_out.write(f"# Backup of {input_file}\n# Created by cleanup script\n\n")
        f_out.writelines(f_in.readlines())
    print(f"Created backup at: {backup_file}")
    with open(input_file, "r") as f:
        lines = f.readlines()
    methods = {
        "get_text_response": {"start": None, "end": None},
        "get_json_response": {"start": None, "end": None},
        "is_available": {"start": None, "end": None},
    }
    for i, line in enumerate(lines):
        if (
            "def get_text_response" in line
            and methods["get_text_response"]["start"] is None
        ):
            methods["get_text_response"]["start"] = i
        elif (
            "def get_json_response" in line
            and methods["get_json_response"]["start"] is None
        ):
            methods["get_json_response"]["start"] = i
        elif "def is_available" in line and methods["is_available"]["start"] is None:
            methods["is_available"]["start"] = i
    method_order = [m for m in methods if methods[m]["start"] is not None]
    method_order.sort(key=lambda x: methods[x]["start"])
    for i, method in enumerate(method_order):
        if i < len(method_order) - 1:
            methods[method]["end"] = methods[method_order[i + 1]]["start"]
        else:
            methods[method]["end"] = len(lines)
    output = []
    first_method_start = min(
        (methods[m]["start"] for m in methods if methods[m]["start"] is not None)
    )
    output.extend(lines[:first_method_start])
    for method in method_order:
        start = methods[method]["start"]
        end = methods[method]["end"]
        output.extend(lines[start:end])
    with open(input_file, "w") as f:
        f.writelines(output)
    print("Successfully cleaned up grok_interface.py")
    print("Removed duplicate method implementations.")


if __name__ == "__main__":
    clean_grok_interface()
