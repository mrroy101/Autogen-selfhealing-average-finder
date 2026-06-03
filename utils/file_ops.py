import os
import re


def ensure_parent_dir(file_path: str) -> None:
    parent = os.path.dirname(file_path)
    if parent:
        os.makedirs(parent, exist_ok=True)


def write_text_file(file_path: str, content: str) -> None:
    ensure_parent_dir(file_path)
    with open(file_path, "w", encoding="utf-8") as file:
        file.write(content.strip() + "\n")


def read_text_file(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()


def extract_python_code(text: str) -> str:
    pattern = r"```python\s*(.*?)```"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()

    generic_pattern = r"```\s*(.*?)```"
    generic_match = re.search(generic_pattern, text, re.DOTALL)
    if generic_match:
        return generic_match.group(1).strip()

    return text.strip()