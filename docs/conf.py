import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
SRC_DIRS = sorted((ROOT / "packages").glob("*/src"))

sys.path[:0] = [str(src) for src in SRC_DIRS]

project = "llm-harness"
author = "riz0id"
copyright = "2026, riz0id"
release = "0.0.0"

needs_sphinx = "8.2"

extensions = [
    "sphinx.ext.apidoc",
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
]

exclude_patterns = ["_build", "api/*/modules.rst"]

apidoc_modules = [
    {
        "path": str(pkg),
        "destination": f"api/{pkg.name}",
        "separate_modules": True,
        "module_first": True,
        "automodule_options": {"members", "show-inheritance", "undoc-members"},
    }
    for src in SRC_DIRS
    for pkg in sorted(src.iterdir())
    if (pkg / "__init__.py").is_file()
]

autodoc_member_order = "bysource"

python_maximum_signature_line_length = 88
python_use_unqualified_type_names = True

html_theme = "alabaster"
