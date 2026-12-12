from strands import tool

from config import WORKSPACE

from ._comun import recortar, ruta_segura

CARPETAS_IGNORADAS = {".git", "node_modules", "__pycache__", ".venv", "venv"}


@tool
def listar_archivos() -> str:
    """Lista los archivos de la carpeta de trabajo."""
    archivos = []
    for p in WORKSPACE.rglob("*"):
        relativa = p.relative_to(WORKSPACE)
        if p.is_file() and not CARPETAS_IGNORADAS & set(relativa.parts):
            archivos.append(relativa.as_posix())
    return recortar("\n".join(sorted(archivos))) or "La carpeta de trabajo está vacía."


@tool
def leer_archivo(ruta: str) -> str:
    """Lee el contenido de un archivo de la carpeta de trabajo.

    Args:
        ruta: Ruta relativa a la carpeta de trabajo, por ejemplo "src/main.py".
    """
    try:
        return recortar(ruta_segura(ruta).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return f"Error: el archivo '{ruta}' no existe."
    except Exception as e:
        return f"Error al leer '{ruta}': {e}"


@tool
def escribir_archivo(ruta: str, contenido: str) -> str:
    """Crea o sobrescribe un archivo en la carpeta de trabajo.

    Args:
        ruta: Ruta relativa a la carpeta de trabajo, por ejemplo "src/utils.py".
        contenido: Contenido completo del archivo.
    """
    try:
        destino = ruta_segura(ruta)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(contenido, encoding="utf-8")
        return f"Archivo guardado: {ruta}"
    except Exception as e:
        return f"Error al escribir '{ruta}': {e}"