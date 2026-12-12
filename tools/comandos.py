import subprocess

from strands import tool

from config import CMD_TIMEOUT, WORKSPACE

from ._comun import pedir_confirmacion, recortar


@tool
def ejecutar_comando(comando: str) -> str:
    """Ejecuta un comando de terminal en la carpeta de trabajo, por ejemplo para
    ejecutar un script o pasar los tests. El usuario debe aprobarlo.

    Args:
        comando: El comando a ejecutar, por ejemplo "python -m pytest".
    """
    if not pedir_confirmacion(f"¿Ejecutar '{comando}'?"):
        return "El usuario no ha permitido ejecutar el comando."
    try:
        r = subprocess.run(
            comando, shell=True, cwd=WORKSPACE, capture_output=True,
            text=True, timeout=CMD_TIMEOUT, stdin=subprocess.DEVNULL,
        )
    except subprocess.TimeoutExpired:
        return f"Error: el comando tardó más de {CMD_TIMEOUT} segundos."
    # Se conserva el final: ahí suelen estar el traceback o el resumen de los tests
    salida = recortar(r.stdout, quedarse_con_final=True)
    errores = recortar(r.stderr, quedarse_con_final=True)
    return f"Código de salida: {r.returncode}\nSalida:\n{salida}\nErrores:\n{errores}"