from strands import Agent
from strands.models.ollama import OllamaModel

model = OllamaModel(
    host="http://localhost:11434",
    model_id="qwen3.5:9b",
    keep_alive="10m",
    additional_args={"think": False},  # quítalo si quieres razonamiento
)

agent = Agent(
    model=model,
    system_prompt=(
        "Eres un ingeniero de software senior. "
        "Responde en español de forma clara y concisa."
    ),
)

if __name__ == "__main__":
    print("Agente local con Ollama listo. Escribe 'salir' para terminar.")
    while True:
        tarea = input("\nTú > ").strip()
        if not tarea:
            continue
        if tarea.lower() in {"salir", "exit"}:
            break
        print()
        agent(tarea)
        print()