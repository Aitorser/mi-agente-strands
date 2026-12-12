# conftest.py: pytest lo carga antes que nada; así los tests usan una carpeta temporal
import os
import tempfile

os.environ["AGENT_WORKSPACE"] = tempfile.mkdtemp()