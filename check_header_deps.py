"""
check_header_deps.py
Inspect top-level imports in a Python file, check availability in the active
environment, map import names to PyPI names, and print a pip install command.
"""

import ast
import importlib.util
import sys
from pathlib import Path

# Map top-level import names -> PyPI distribution names when they differ
IMPORT_TO_PYPI = {
    "asdf": "asdf",
    "bagpipes": "bagpipes",
    "bs4": "beautifulsoup4",
    "corner": "corner",
    "datashader": "datashader",
    "drizzlepac": "drizzlepac",
    "emcee": "emcee",
    "fitz": "pymupdf",
    "grizli": "grizli",
    "h5py": "h5py",
    "lenstronomy": "lenstronomy",
    "matplotlib": "matplotlib",
    "mastquery": "mastquery",
    "mplcyberpunk": "mplcyberpunk",
    "NebulaBayes": "nebulabayes",
    "numpy": "numpy",
    "pandas": "pandas",
    "photutils": "photutils",
    "PIL": "pillow",
    "pingouin": "pingouin",
    "plotly": "plotly",
    "regions": "regions",
    "reproject": "reproject",
    "roman_datamodels": "roman-datamodels",
    "scipy": "scipy",
    "seaborn": "seaborn",
    "skimage": "scikit-image",
    "sklearn": "scikit-learn",
    "statsmodels": "statsmodels",
    "tqdm": "tqdm",
    "uncertainties": "uncertainties",
    "venn": "venn",
    "vorbin": "vorbin",
    "webbpsf": "webbpsf",
}

stdlib_modules = set(sys.stdlib_module_names)


def get_top_level_imports(py_file: Path) -> list[str]:
    tree = ast.parse(py_file.read_text(encoding="utf-8"))
    found: list[str] = []
    seen: set[str] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                if top not in stdlib_modules and top not in seen:
                    seen.add(top)
                    found.append(top)
        elif isinstance(node, ast.ImportFrom) and node.module:
            top = node.module.split(".")[0]
            if top not in stdlib_modules and top not in seen:
                seen.add(top)
                found.append(top)
    return found


def main(target: str = "header.py") -> None:
    imports = get_top_level_imports(Path(target))
    missing_imports: list[str] = []
    pip_targets: list[str] = []

    for mod in imports:
        if importlib.util.find_spec(mod) is None:
            missing_imports.append(mod)
            pkg = IMPORT_TO_PYPI.get(mod, mod)
            if pkg not in pip_targets:
                pip_targets.append(pkg)

    print(f"Total third-party top-level imports checked: {len(imports)}")
    print(f"Missing modules ({len(missing_imports)}): {missing_imports}\n")

    if pip_targets:
        print("Run this to install missing packages:")
        print("pip install " + " ".join(pip_targets))
    else:
        print("All imported packages are already installed in this environment!")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "header.py")