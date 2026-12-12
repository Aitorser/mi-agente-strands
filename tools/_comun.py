"""Funciones auxiliares que usan las tools. No son tools: el modelo no las ve."""
from pathlib import Path

from config import MAX_SALIDA, WORKSPACE


def ruta_segura(ruta: str) -> Path:
    """Convierte una ruta relativa en absoluta y comprueba que está dentro del workspace."""
    destino = (WORKSPACE / ruta).resolve()
    if not destino.is_relative_to(WORKSPACE):
        raise ValueError("solo se permite trabajar dentro de la carpeta de trabajo")
    return destino


def recortar(texto: str, limite: int = MAX_SALIDA, quedarse_con_final: bool = False) -> str:
    """Recorta un texto largo y avisa de cuántos caracteres se han omitido.

    Con quedarse_con_final=True conserva el final (útil en la salida de comandos,
    donde los errores y resúmenes suelen aparecer al final).
    """
    if len(texto) <= limite:
        return texto
    omitidos = len(texto) - limite
    aviso = f"[... {omitidos} caracteres omitidos ...]"
    if quedarse_con_final:
        return f"{aviso}\n{texto[-limite:]}"
    return f"{texto[:limite]}\n{aviso}"


def pedir_confirmacion(mensaje: str) -> bool:
    """Pregunta al usuario por terminal. Está aparte para poder sustituirla en los tests."""
    return input(f"\n{mensaje} [s/N] ").strip().lower() in {"s", "si", "sí"}