# AI Memory System 🧠

An experimental conversational AI backend that gives an assistant **long-term memory**. It extracts useful user-related facts from conversations, stores them in ChromaDB, and retrieves relevant memories to help answer future questions.

The goal is to avoid sending an entire conversation history to the language model on every request. Instead, the system retrieves a small number of relevant memories and combines them with recent conversation messages.

> **Status:** Work in progress. The README describes the code and project structure shared in this repository discussion. Some setup and execution details may need adjustment to match your local environment.

---

## Contents

- [Features](#-features)
- [How It Works](#-how-it-works)
- [Architecture](#-architecture)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Memory Storage](#-memory-storage)
- [Tools](#-tools)
- [Setup and Installation](#-setup-and-installation)
- [Environment Variables](#-environment-variables)
- [Running the Project](#-running-the-project)
- [Current Limitations](#-current-limitations)
- [Future Improvements](#-future-improvements)

## ✨ Features

- **Long-term conversational memory:** Stores useful facts about a user, such as preferences, background, goals, and ongoing projects.
- **Semantic memory retrieval:** Uses embeddings to find memories related to the user's current query.
- **Selective memory saving:** Uses an LLM with structured output to decide whether a conversation contains information worth remembering.
- **Memory updates:** Compares newly extracted facts with retrieved memories and decides whether to add a new fact or update an existing one.
- **Stable memory keys:** Uses meaningful keys to identify memory topics.
- **Recent conversation context:** Passes recent messages (up to the last six in the shown agent code) to the assistant.
- **Research and information tools:** Includes DuckDuckGo, arXiv, and Wikipedia search tools.

## 🧠 How It Works

The application uses **LangGraph** to coordinate the memory workflow.

1. **Memory retrieval** — The user's query is converted into an embedding and searched against the ChromaDB memory collection.
2. **AI response** — The assistant receives the current query, retrieved memories, and recent conversation messages, then generates a response.
3. **Memory decision and fact extraction** — A structured-output LLM decides whether the user's query contains useful long-term information and extracts relevant facts.
4. **Conditional routing** — If the decision says not to save, the graph ends. If it says to save, the workflow continues.
5. **Memory update** — Another structured-output LLM compares extracted facts with the memories retrieved earlier and proposes `add` or `update` operations.
6. **Persistence** — The resulting facts are upserted into the ChromaDB collection.

### Workflow Diagram

```mermaid
flowchart TD
    A([Start / User Query]) --> B[Memory Retrieval]
    B --> C[AI Agent]
    C --> D[Memory Decision and Fact Extraction]
    D --> E{Should Save?}
    E -- No --> F([End])
    E -- Yes --> G[Extracted Memory Updater]
    G --> H[Add or Update in ChromaDB]
    H --> F
```

## 🏗️ Architecture

The code is separated into three main areas:

| Area | Responsibility |
|---|---|
| `agent/` | LangGraph workflow, LLM configuration, nodes, prompts, and Pydantic schemas |
| `memory/` | Text embedding and ChromaDB memory storage/retrieval |
| `Tools/` | External information-search tools |

The screenshot also shows a `src/` directory and a `main.py` file. Their contents were not included in the code shared here, so their exact responsibilities are not documented below.

## 🧰 Technology Stack

| Technology | Usage in the shared code |
|---|---|
| Python 3.13+ | Backend language (as specified in `pyproject.toml`) |
| LangGraph | Builds and runs the conditional agent workflow |
| LangChain | Chat model initialization, prompts, messages, and tool wrappers |
| ChromaDB | Persistent vector database |
| OpenRouter | Provides the embedding endpoint and Qwen chat model endpoint |
| Google Gemini | Used for memory decision and memory-update structured outputs; also configured as a Google chat model |
| OpenAI Python SDK | Calls the OpenRouter embeddings API |
| Pydantic | Defines graph state and structured LLM output schemas |
| python-dotenv | Loads environment variables from `.env` |
| FastAPI and Uvicorn | Included as project dependencies; API implementation was not part of the code shared here |
| DuckDuckGo, arXiv, Wikipedia | Information-search integrations |

## 📁 Project Structure

Based on the VS Code Explorer screenshot and the code shared:

```text
Ai_memory/
└── backend/
    ├── agent/
    │   ├── graph.py
    │   ├── llm_models.py
    │   ├── nodes.py
    │   ├── prompts.py
    │   └── schemas.py
    │
    ├── memory/
    │   ├── embedding.py
    │   └── memory_rag.py
    │
    ├── src/
    ├── Tools/
    ├── chroma_data/          # Persistent ChromaDB data (created/used locally)
    ├── .env                  # Local secrets; do not commit
    ├── .gitignore
    ├── .python-version
    ├── main.py
    ├── pyproject.toml
    ├── requirement.txt
    ├── test.py
    ├── test2.py
    └── uv.lock
```

`__pycache__/` and `.venv/` are local generated/environment folders and are not shown as source modules.

## 💾 Memory Storage

The memory layer is implemented in `memory/embedding.py` and `memory/memory_rag.py`.

### Embeddings

The `embed_text()` function sends text to the OpenRouter embeddings API using:

```text
liquid/lfm-2.5-embedding-350m:free
```

The returned vector is used for both storing memories and searching for relevant memories.

### ChromaDB

A persistent ChromaDB client is created with:

```python
client = chromadb.PersistentClient(path="./chroma_data")
```

The LangChain Chroma wrapper uses the collection:

```text
memory
```

### Adding or updating a memory

The `add_memory(key, text, metadata=None)` function:

- Requires a key and text.
- Adds a timestamp to the metadata.
- Stores the key in metadata.
- Generates an embedding for the text.
- Uses ChromaDB `upsert()` with the key as the record ID.

Because `upsert()` uses the key as the ID, saving another fact with the same key replaces the existing record for that ID.

Example memory categories could include:

| Key | Example |
|---|---|
| `self_info` | A user's name or background |
| `preferences` | A user's likes and dislikes |
| `current_project` | A project the user is working on |
| `learning_goals` | Topics or skills the user wants to learn |

These are examples of possible keys; the updater generates keys for new facts.

### Recalling memories

The `recall(query, k=3)` function:

1. Embeds the query.
2. Searches the `memory` collection for up to three results by default.
3. Reads each result's ID, document, and distance.
4. Returns only results whose distance is at or below the configured threshold.

The current code sets:

```python
THRESHOLD = 1.7  # temporary threshold
```

This is explicitly a temporary value in the code. The appropriate threshold depends on the embedding model and distance metric and should be evaluated with real queries.

## 🤖 LLM Configuration

The shared `agent/llm_models.py` configures:

| Model variable | Model | Purpose in the code |
|---|---|---|
| `google_llm` | `gemini-2.5-flash` | Configured Google GenAI chat model |
| `openai_llm` | `qwen/qwen3-32b` via OpenRouter | Generates the assistant's response |
| `extraction_llm` | `gemini-2.5-flash` | Extracts memory decisions and updates |
| `decision_llm` | Structured output from `extraction_llm` | Returns a `MemoryDecision` |
| `extracted_facts_updater_llm` | Structured output from `extraction_llm` | Returns a `MemoryUpdates` object |

The memory decision schema contains `should_save` and `extracted_facts`. The update schema contains a list of updates with an action (`add` or `update`), a key, and a fact.

## 🔎 Tools

The `Tools/` directory contains three tool functions in the shared code:

- **DuckDuckGo search** — Searches the web for a query.
- **arXiv search** — Finds up to three relevant research papers and returns their titles, links, summaries, authors, and publication dates.
- **Wikipedia search** — Uses Wikipedia's search API and returns page titles, descriptions, and excerpts.

These tools are defined with LangChain's `@tool` decorator. In the graph and agent code shared for this README, they are **not yet connected to the agent through tool calling or a ToolNode**. They are available as separately defined tools; the example at the bottom of the shared code directly invokes the Wikipedia tool.

## ⚙️ Setup and Installation

### Prerequisites

- Python 3.13 or a compatible version.
- Git.
- [uv](https://docs.astral.sh/uv/) package manager.
- API keys for the providers used by your configuration.

### 1. Clone the repository

```bash
git clone https://github.com/sohanbhatta009/Ai_memory_system.git
```

### 2. Navigate to the backend

```bash
cd Ai_memory_system/Ai_memory/backend
```

### 3. Install dependencies

The project contains `pyproject.toml` and `uv.lock`, so you can install the declared dependencies with:

```bash
uv sync
```

If you prefer to activate the environment manually:

```bash
.venv\Scripts\activate
```

The activation command above is for Windows PowerShell. On other operating systems, use the appropriate virtual-environment activation command.

## 🔑 Environment Variables

Create a `.env` file in the backend directory, where `load_dotenv()` can find it.

The shared code reads these variable names:

```env
GOOGLE_API_KEY=your_google_api_key
OPENAI_ROUTER_KEY=your_openrouter_api_key
```

- `GOOGLE_API_KEY` is used by the Google Gemini model configuration.
- `OPENAI_ROUTER_KEY` is used by the OpenRouter chat and embedding clients.

**Important:** Keep your API keys private. Do not commit `.env` to GitHub. The code also loads environment variables without always passing an explicit key to every model constructor, so make sure the relevant variable is available in the process environment.

## ▶️ Running the Project

The repository screenshot includes `main.py`, `test.py`, and `test2.py`, but their contents were not included in the shared source. Therefore, the exact application startup command and API route cannot be confirmed from the available code.

If `main.py` is your intended entry point, inspect its contents and run it from the backend directory, for example:

```bash
uv run main.py
```

To run one of the local test scripts:

```bash
uv run test.py
```

The LangGraph workflow is compiled in `agent/graph.py` as `compiled_graph`. The code that invokes this graph and supplies its initial state should be checked in your entry point or API layer.

## ⚠️ Current Limitations

The following points are worth keeping in mind based on the code shared:

- The memory similarity threshold is marked temporary and has not been shown to be evaluated.
- The current retrieval function returns up to three matching memories by default.
- The agent formats the last six messages from `state.messages`.
- The graph's memory update node receives the memories retrieved at the start of the workflow; it does not perform a second retrieval.
- The search tools are defined but are not yet wired into the shown LangGraph agent.
- FastAPI is listed as a dependency, but the API implementation and routes were not included in the shared code.
- The `add_and_update` node calls `add_memory()` for each update. The `action` is printed for logging, while persistence is performed through the same upsert function for both `add` and `update`.
- The project uses a local persistent ChromaDB directory. Its path depends on the process's working directory.

## 🛣️ Future Improvements

- [ ] Connect DuckDuckGo, arXiv, and Wikipedia tools to the LangGraph agent.
- [ ] Add and document FastAPI endpoints.
- [ ] Evaluate embedding retrieval quality and tune the distance threshold.
- [ ] Add tests for memory extraction, retrieval, updates, and duplicate handling.
- [ ] Improve handling of conflicting or outdated user facts.
- [ ] Add memory deletion and user-controlled memory management.
- [ ] Add user/session isolation before supporting multiple users.
- [ ] Add logging and error handling for production use.
- [ ] Build a frontend chat interface.
- [ ] Document deployment and production configuration.

## 👨‍💻 Author

**Sohan Bhatta**

GitHub: [@sohanbhatta009](https://github.com/sohanbhatta009)

**Repository:** [Ai_memory_system](https://github.com/sohanbhatta009/Ai_memory_system)

---

If you find this project interesting, feel free to explore the repository and follow its development.
