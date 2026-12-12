# mi-agente-strands

Agente de programación que funciona **en local**, construido con [Strands Agents](https://strandsagents.com) y un modelo de [Ollama](https://ollama.com).

Es un proyecto de aprendizaje. El objetivo es entender, con poco código, las piezas de un agente de programación como Claude Code o Cursor:

- un modelo de lenguaje;
- un *system prompt* que le dice cómo trabajar;
- unas herramientas (*tools*) para leer, escribir y ejecutar;
- un bucle que conversa con el usuario.

Tú le pides una tarea y el agente revisa los archivos, escribe código y lo ejecuta para comprobar que funciona. Todo ocurre dentro de una carpeta de trabajo aislada y siempre con tu permiso antes de ejecutar comandos.

## Funcionalidades

- **Funciona sin conexión y sin coste:** usa un modelo de Ollama en tu máquina (por defecto `qwen3.5:9b`).
- **Cuatro herramientas:** listar, leer y escribir archivos, y ejecutar comandos de terminal.
- **Carpeta de trabajo aislada:** el agente no puede leer ni escribir fuera de ella. Las rutas como `../` se rechazan.
- **Confirmación de comandos:** el agente te pregunta `[s/N]` antes de ejecutar cualquier comando.
- **Salidas recortadas:** los archivos y las salidas de comandos muy largos se recortan para no llenar el contexto del modelo. En la salida de un comando se conserva el final, que es donde suelen estar el error o el resumen de los tests.
- **Prompt editable:** las instrucciones del agente están en [prompts/system.md](prompts/system.md). El comando `/reset` las recarga sin reiniciar el programa.
- **Configuración por `.env`:** puedes cambiar el modelo, el contexto, la carpeta de trabajo o los límites sin tocar el código.
- **Tests** de las herramientas y de las protecciones de seguridad.

## Requisitos

- Python 3.10 o superior.
- [Ollama](https://ollama.com/download) instalado y en marcha.
- Un modelo que admita *tool calling*. Por ejemplo:

  ```bash
  ollama pull qwen3.5:9b
  ```

## Instalación

```powershell
git clone <url-del-repo>
cd mi-agente-strands

python -m venv .venv
.\.venv\Scripts\Activate.ps1      # Windows (PowerShell)
# source .venv/bin/activate       # Linux / macOS

pip install -r requirements.txt
copy .env.example .env            # en Linux / macOS: cp .env.example .env
```

## Uso

```powershell
python agent.py
```

```
Agente listo (qwen3.5:9b) en C:\Proyectos\mi-agente-strands\workspace
Comandos: /reset (borra el historial y recarga el prompt), salir.

Tú > Crea un script que calcule los 20 primeros números de Fibonacci y ejecútalo

¿Ejecutar 'python fibonacci.py'? [s/N] s
...
```

| Comando  | Qué hace                                                 |
|----------|----------------------------------------------------------|
| `/reset` | Borra el historial de la conversación y recarga el prompt |
| `salir`  | Cierra el agente (también `exit` o `Ctrl+C`)              |

Por defecto, el agente trabaja en la carpeta `workspace/` del repositorio, que git ignora. Para que trabaje sobre otro proyecto, define `AGENT_WORKSPACE` en el `.env`.

## Configuración

Todas las variables son opcionales y se definen en `.env` (consulta [.env.example](.env.example)):

| Variable            | Por defecto              | Descripción                                                  |
|---------------------|--------------------------|--------------------------------------------------------------|
| `OLLAMA_HOST`       | `http://localhost:11434` | Dirección del servidor de Ollama                             |
| `OLLAMA_MODEL`      | `qwen3.5:9b`             | Modelo que usa el agente                                     |
| `OLLAMA_NUM_CTX`    | `16384`                  | Tamaño de la ventana de contexto, en tokens                  |
| `AGENT_WORKSPACE`   | `./workspace`            | Carpeta en la que puede trabajar el agente                   |
| `AGENT_PROMPT`      | `prompts/system.md`      | Archivo del *system prompt*                                  |
| `AGENT_CMD_TIMEOUT` | `60`                     | Segundos máximos por comando                                 |
| `AGENT_MAX_SALIDA`  | `8000`                   | Máximo de caracteres que una herramienta devuelve al modelo  |

## Herramientas del agente

| Tool               | Qué hace                                                                                        |
|--------------------|-------------------------------------------------------------------------------------------------|
| `listar_archivos`  | Lista los archivos de la carpeta de trabajo, sin `.git`, `node_modules`, `.venv`, etc.          |
| `leer_archivo`     | Devuelve el contenido de un archivo                                                             |
| `escribir_archivo` | Crea o sobrescribe un archivo y crea las carpetas necesarias                                    |
| `ejecutar_comando` | Ejecuta un comando en la carpeta de trabajo, tras tu confirmación, con un tiempo máximo         |

Las herramientas son funciones de Python con el decorador `@tool` de Strands. El modelo usa el *docstring* y los tipos de los parámetros para decidir cuándo y cómo llamarlas. Si algo falla, la herramienta devuelve el error como texto en vez de lanzar una excepción, para que el modelo pueda leerlo y corregirse.

Las herramientas se ejecutan de una en una (`SequentialToolExecutor`) para que no aparezcan dos confirmaciones a la vez.

## Estructura del proyecto

```
mi-agente-strands/
├── agent.py            # Crea el agente (modelo + prompt + tools) y el bucle de conversación
├── config.py           # Lee el .env y expone la configuración
├── prompts/
│   └── system.md       # Instrucciones del agente ($OS_NAME se sustituye por el sistema operativo)
├── tools/
│   ├── __init__.py     # Lista TOOLS que se entrega al agente
│   ├── archivos.py     # listar_archivos, leer_archivo, escribir_archivo
│   ├── comandos.py     # ejecutar_comando
│   └── _comun.py       # Funciones auxiliares (no son tools): ruta_segura, recortar, pedir_confirmacion
├── tests/
│   ├── conftest.py     # Hace que los tests usen una carpeta de trabajo temporal
│   └── test_tools.py   # Tests de las tools y de las protecciones de seguridad
├── .env.example        # Plantilla de configuración
├── pytest.ini
└── requirements.txt
```

## Tests

```powershell
python -m pytest
```

Los tests no necesitan Ollama, porque prueban las herramientas directamente. Usan una carpeta temporal, así que no tocan tu `workspace/`. La confirmación de comandos se sustituye con `monkeypatch`, de modo que los tests no se quedan esperando tu respuesta.

## Seguridad

Un agente que escribe archivos y ejecuta comandos necesita límites. En este proyecto son:

- **Carpeta de trabajo:** `ruta_segura` resuelve cada ruta y rechaza cualquiera que acabe fuera del workspace.
- **Confirmación humana:** ningún comando se ejecuta sin un `s` explícito.
- **Tiempo máximo:** los comandos se cortan a los `AGENT_CMD_TIMEOUT` segundos y no pueden quedarse esperando una entrada por teclado.

Ten en cuenta que, una vez aprobado, un comando se ejecuta con tus permisos y **puede** acceder fuera del workspace (por ejemplo, con `cd ..`). Lee cada comando antes de aprobarlo.

## Ideas para seguir aprendiendo

- Una tool `editar_archivo(ruta, texto_viejo, texto_nuevo)` para hacer cambios parciales sin reescribir el archivo entero.
- Una tool de búsqueda en el código (tipo `grep`).
- Guardar un registro de las conversaciones y de las llamadas a tools.
- Probar distintos modelos y prompts y comparar los resultados.

## Licencia

[MIT](LICENSE)
