"""Configuración del agente. Todo lo que se cambia sin tocar código vive aquí."""
import os
import platform
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).parent
load_dotenv(RAIZ / ".env")

# Modelo
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
MODEL_ID = os.getenv("OLLAMA_MODEL", "qwen3.5:9b")
NUM_CTX = int(os.getenv("OLLAMA_NUM_CTX", "16384"))

# Agente
WORKSPACE = Path(os.getenv("AGENT_WORKSPACE", RAIZ / "workspace")).resolve()
PROMPT_FILE = RAIZ / os.getenv("AGENT_PROMPT", "prompts/system.md")
CMD_TIMEOUT = int(os.getenv("AGENT_CMD_TIMEOUT", "60"))
# Máximo de caracteres que una tool devuelve al modelo (para no llenar el contexto)
MAX_SALIDA = int(os.getenv("AGENT_MAX_SALIDA", "8000"))

OS_NAME = {"Darwin": "macOS"}.get(platform.system(), platform.system())

WORKSPACE.mkdir(parents=True, exist_ok=True)