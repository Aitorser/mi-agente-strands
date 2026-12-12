from string import Template

from strands import Agent
from strands.models.ollama import OllamaModel
from strands.tools.executors import SequentialToolExecutor

import config
from tools import TOOLS


def cargar_prompt() -> str:
    texto = config.PROMPT_FILE.read_text(encoding="utf-8")
    return Template(texto).safe_substitute(OS_NAME=config.OS_NAME)


def crear_agente() -> Agent:
    model = OllamaModel(
        host=config.OLLAMA_HOST,
        model_id=config.MODEL_ID,
        options={"num_ctx": config.NUM_CTX},
    )
    return Agent(
        model=model,
        system_prompt=cargar_prompt(),
        tools=TOOLS,
        tool_executor=SequentialToolExecutor(),  # una tool cada vez (por las confirmaciones)
    )


def main() -> None:
    agent = crear_agente()
    print(f"Agente listo ({config.MODEL_ID}) en {config.WORKSPACE}")
    print("Comandos: /reset (borra el historial y recarga el prompt), salir.")

    while True:
        try:
            tarea = input("\nTú > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not tarea:
            continue
        if tarea.lower() in {"salir", "exit"}:
            break
        if tarea == "/reset":
            agent = crear_agente()
            print("Historial borrado y prompt recargado.")
            continue
        try:
            agent(tarea)
        except Exception as e:
            print(f"\n[Error] {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()