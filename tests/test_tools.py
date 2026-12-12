import os

import pytest

from config import MAX_SALIDA, WORKSPACE
from tools import comandos, escribir_archivo, leer_archivo
from tools._comun import recortar, ruta_segura


# --- Seguridad: el agente no puede salir del workspace ---

def test_ruta_segura_rechaza_rutas_fuera_del_workspace():
    with pytest.raises(ValueError):
        ruta_segura("../fuera.txt")


def test_ruta_segura_acepta_rutas_dentro_del_workspace():
    assert ruta_segura("src/main.py") == WORKSPACE / "src" / "main.py"


def test_no_lee_archivos_fuera_del_workspace(tmp_path):
    # El archivo EXISTE fuera del workspace: si la protección fallara, se leería
    secreto = tmp_path / "secreto.txt"
    secreto.write_text("CONTENIDO SECRETO", encoding="utf-8")
    ruta_relativa = os.path.relpath(secreto, WORKSPACE)  # algo como "../pytest-.../secreto.txt"

    resultado = leer_archivo(ruta_relativa)

    assert "CONTENIDO SECRETO" not in resultado
    assert "solo se permite trabajar dentro de la carpeta de trabajo" in resultado


def test_no_escribe_fuera_del_workspace(tmp_path):
    destino = tmp_path / "intruso.txt"
    resultado = escribir_archivo(os.path.relpath(destino, WORKSPACE), "x")

    assert not destino.exists()
    assert "Error" in resultado


# --- Archivos ---

def test_escribir_y_leer():
    escribir_archivo("a.txt", "hola")
    assert leer_archivo("a.txt") == "hola"


def test_leer_archivo_grande_se_recorta():
    escribir_archivo("grande.txt", "x" * (MAX_SALIDA + 500))
    resultado = leer_archivo("grande.txt")

    assert resultado.startswith("x" * 100)
    assert "500 caracteres omitidos" in resultado


# --- Recorte de salidas ---

def test_recortar_no_toca_textos_cortos():
    assert recortar("hola", limite=10) == "hola"


def test_recortar_conserva_el_principio():
    resultado = recortar("abcdefghij", limite=3)
    assert resultado.startswith("abc")
    assert "7 caracteres omitidos" in resultado


def test_recortar_conserva_el_final():
    resultado = recortar("abcdefghij", limite=3, quedarse_con_final=True)
    assert resultado.endswith("hij")
    assert "7 caracteres omitidos" in resultado


# --- Comandos ---

def test_comando_rechazado(monkeypatch):
    monkeypatch.setattr(comandos, "pedir_confirmacion", lambda _: False)
    assert "no ha permitido" in comandos.ejecutar_comando("echo hola")


def test_comando_aprobado(monkeypatch):
    monkeypatch.setattr(comandos, "pedir_confirmacion", lambda _: True)
    assert "hola" in comandos.ejecutar_comando("echo hola")
