"""
Empfohlene Pylint-Ignores für bessere Produktivität
"""

RECOMMENDED_IGNORES = {
    "too-few-public-methods": "Oft bei Data Classes oder Mixins",
    "too-many-arguments": "Bei Konfigurationsfunktionen akzeptabel",
    "too-many-instance-attributes": "Bei komplexen Datenstrukturen normal",
    "line-too-long": "Wenn Black verwendet wird",
    "missing-module-docstring": "Bei __init__.py oder Test-Dateien",
    "unused-argument": "Bei Callback-Funktionen oder Interface-Implementierungen",
    "broad-except": "Bei Top-Level Exception Handling",
}
FILE_SPECIFIC_IGNORES = {
    "tests/": ["missing-docstring", "too-many-public-methods"],
    "migrations/": ["invalid-name", "missing-docstring"],
    "__init__.py": ["missing-module-docstring"],
}
