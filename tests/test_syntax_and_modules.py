import pathlib
import py_compile
import pytest

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent.parent / "scripts"
PYTHON_FILES = sorted(SCRIPTS_DIR.glob("*.py"))

def test_scripts_directory_not_empty():
    assert len(PYTHON_FILES) > 0, "No se encontraron scripts Python en /scripts"

@pytest.mark.parametrize("script_path", PYTHON_FILES, ids=lambda p: p.name)
def test_python_syntax_compilation(script_path):
    """Verifica que cada módulo del motor compila a bytecode sin errores de sintaxis."""
    py_compile.compile(str(script_path), doraise=True)
