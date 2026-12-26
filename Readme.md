# Mindforge 🧠

**A memory-driven personal AI assistant built with Python, Google Gemini, Mem0, and Qdrant.**

Mindforge is a command-line AI assistant that combines conversational context with persistent long-term memory. It uses Google Gemini to generate responses and Mem0 to extract, store, and retrieve relevant user memories.

It supports both **Mem0 OSS with locally hosted Qdrant** and **Mem0 Cloud**, providing two approaches to building memory-enabled AI applications.

## ✨ Features

- **Conversational AI:** Generate intelligent responses using Google's Gemini models.
- **Short-term Memory:** Maintain recent conversation history within a user session.
- **Long-term Memory:** Store and retrieve relevant user information using Mem0.
- **Semantic Memory Search:** Retrieve relevant memories based on the user's latest message.
- **Dual Memory Implementations:** Supports Mem0 OSS and Mem0 Cloud.
- **Local Vector Database:** Use Qdrant for vector storage in the OSS implementation.
- **Memory Management:** View, delete individual memories, or clear all memories.
- **Session Management:** Start a new conversation without deleting long-term memories.
- **Unit Testing:** Test chat and memory services using pytest.

---

## 🏗️ System Architecture

Mindforge separates conversation handling, memory management, and AI response generation into independent responsibilities.

```mermaid
flowchart TD
    U["User"] --> CLI["CLI Interface"]
    CLI --> CHAT["Chat Service"]

    CHAT --> SESSION["Short-term Memory<br/>Session History"]
    CHAT --> MS["Memory Service"]

    MS --> MEM0["Mem0"]
    MEM0 --> RETRIEVE["Memory Retrieval"]
    MEM0 --> STORE["Memory Storage"]

    RETRIEVE --> CHAT
    CHAT --> GEMINI["Google Gemini API"]
    GEMINI --> RESPONSE["Assistant Response"]
    RESPONSE --> CLI

    STORE --> BACKEND["Configured Memory Backend"]
    BACKEND --> OSS["Qdrant - OSS"]
    BACKEND --> CLOUD["Mem0 Cloud"]
```

### Component Responsibilities

| Component | Responsibility |
|---|---|
| CLI Interface | Accepts user messages and commands |
| Chat Service | Coordinates conversations, builds prompts, and generates responses |
| Memory Service | Handles memory operations |
| Mem0 | Extracts, stores, and retrieves relevant memories |
| Gemini | Generates assistant responses |
| Qdrant | Provides vector storage for the OSS implementation |

### How Mindforge Works

1. The user enters a message through the CLI.
2. The Chat Service retrieves recent conversation history.
3. The Memory Service searches Mem0 for relevant long-term memories.
4. The Chat Service combines retrieved memories, conversation history, and the latest user message into a prompt.
5. Gemini generates the response.
6. Conversation history is updated.
7. The user's message is submitted to Mem0 for memory extraction and storage.

---

## 🧠 Understanding Mindforge Memory

Mindforge uses two distinct memory mechanisms to provide conversational continuity and persistent user context.

### 1. Short-term Memory vs Long-term Memory

```mermaid
flowchart TB
    USER["User Message"] --> CHAT["Chat Service"]

    CHAT --> STM["Short-term Memory"]
    CHAT --> LTM["Long-term Memory"]

    STM --> RAM["Python Dictionary<br/>self.sessions"]
    LTM --> MEM0["Mem0 Memory Service"]

    RAM --> CONTEXT["Combined Context"]
    MEM0 --> CONTEXT

    CONTEXT --> GEMINI["Gemini API"]
    GEMINI --> ANSWER["Assistant Response"]
```

| Memory Type | Short-term Memory | Long-term Memory |
|---|---|---|
| Purpose | Maintains recent conversation context | Stores relevant user information |
| Storage | Python dictionary | Mem0 backend |
| Lifetime | Current application process | Persists across sessions |
| Retrieval | Direct session lookup | Semantic memory search |
| Example | Previous questions and answers | User's name, interests, and preferences |

### Short-term Memory

Short-term memory maintains recent conversation messages in the application's runtime.

- Stores recent user and assistant messages.
- Helps Gemini understand follow-up questions.
- Maintains separate conversation history for each user ID.
- Uses an in-memory Python dictionary.
- Is lost when the application process stops.

### Long-term Memory

Long-term memory stores useful information extracted from conversations through Mem0.

- Extracts relevant information from user messages.
- Stores memories through Mem0.
- Retrieves relevant information using semantic search.
- Persists independently of the current CLI session.

**Important:** Mem0 stores extracted memories, not necessarily every conversation message verbatim. Short-term history provides the recent conversational sequence, while long-term memory provides relevant information across sessions.

### 2. Memory Lifecycle

The following diagram illustrates what happens to memory during a conversation and after restarting Mindforge.

```mermaid
flowchart TD
    A["User sends a message"] --> B["Chat Service"]

    B --> C["Retrieve session history"]
    B --> D["Search Mem0 for relevant memories"]

    C --> E["Build combined prompt"]
    D --> E

    E --> F["Gemini generates response"]

    F --> G["Update session history"]
    F --> H["Submit user message to Mem0"]

    H --> I["Extract and store useful memories"]

    G --> J["Continue conversation"]

    J --> K["Application stops"]
    K --> L["Short-term history is lost"]

    I --> M["Long-term memories persist"]
```

### Memory Management Commands

| Command | Short-term Memory | Long-term Memory |
|---|---|---|
| `/new` | Clears current session | Remains unchanged |
| `/clear` | Clears current session | Deletes all memories for the user |
| `/exit` | Lost when process ends | Remains unchanged |

---

## 🔀 Mem0 OSS vs Mem0 Cloud

Mindforge supports two memory implementations.

| Feature | Mem0 OSS | Mem0 Cloud |
|---|---|---|
| Memory framework | Mem0 | Mem0 |
| Infrastructure | Self-hosted | Managed cloud service |
| Vector database | Local Qdrant | Managed by cloud service |
| Infrastructure management | Developer-managed | Cloud-managed |
| Data management | Local environment | Cloud environment |
| Setup | Docker + configuration | Cloud credentials and configuration |

### Mem0 OSS Architecture

The OSS implementation uses Qdrant as its vector database.

```mermaid
flowchart TD
    APP["Mindforge Application"]
    MEM0["Mem0 OSS"]
    DOCKER["Docker Compose"]
    QDRANT["Qdrant Container"]
    STORAGE["qdrant_storage Volume"]

    APP --> MEM0
    MEM0 -->|"localhost:6333"| QDRANT
    DOCKER --> QDRANT
    QDRANT --> STORAGE
```

### Start Qdrant

Start the Qdrant container using Docker Compose:

```bash
docker compose up -d
```

Verify the container:

```bash
docker compose ps
```

View container logs:

```bash
docker compose logs -f qdrant
```

Qdrant endpoints:

- HTTP API: `http://localhost:6333`
- gRPC: `localhost:6334`

Stop Qdrant:

```bash
docker compose down
```

The Docker Compose configuration uses a named volume (`qdrant_storage`) to persist vector data across container restarts and recreation.

**Note:** Running `docker compose down -v` removes the associated named volume and its stored data.

### Mem0 Cloud Architecture

The Cloud implementation uses Mem0's managed memory service.

```mermaid
flowchart TD
    APP["Mindforge Application"]
    MS["Memory Service"]
    CLOUD["Mem0 Cloud"]
    STORAGE["Managed Memory Storage"]

    APP --> MS
    MS --> CLOUD
    CLOUD --> STORAGE
```

Configure the required Mem0 Cloud credentials according to your Cloud implementation.

Refer to the [Mem0 Documentation](https://docs.mem0.ai/).

---

## 🔄 Request Lifecycle

This sequence diagram illustrates how Mindforge processes an individual user message.

```mermaid
sequenceDiagram
    actor User
    participant CLI as CLI Interface
    participant Chat as Chat Service
    participant Memory as Memory Service
    participant Mem0
    participant Gemini

    User->>CLI: Send message
    CLI->>Chat: chat(message, user_id)

    Chat->>Chat: Retrieve session history

    Chat->>Memory: Search relevant memories
    Memory->>Mem0: search(query, user_id)
    Mem0-->>Memory: Retrieved memories
    Memory-->>Chat: Search results

    Chat->>Chat: Build combined prompt
    Chat->>Gemini: Generate response
    Gemini-->>Chat: Assistant response

    Chat->>Chat: Update session history

    Chat->>Memory: Add user message
    Memory->>Mem0: Store and infer memories

    Chat-->>CLI: Return assistant response
    CLI-->>User: Display response
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Google Gemini | LLM and embedding model |
| Mem0 | Memory extraction, storage, and retrieval |
| Qdrant | Local vector database for OSS |
| Docker Compose | Qdrant container management |
| pytest | Unit testing |
| python-dotenv | Environment variable management |

### AI Models

| Component | Model |
|---|---|
| Language Model | `gemini-3.5-flash-lite` |
| Embedding Model | `models/gemini-embedding-001` |

---

## 📁 Project Structure

```text
mindforge/
│
├── app/
│   ├── cli/
│   │   ├── interface.py
│   │   └── __init__.py
│   │
│   ├── services/
│   │   ├── chat_service.py
│   │   ├── memory_service.py
│   │   └── __init__.py
│   │
│   ├── config.py
│   ├── main.py
│   └── __init__.py
│
├── examples/
│   ├── 01-mem0-cloud-quickstart.py
│   ├── 02-mem0-oss-quickstart.py
│   ├── 03-chat-with-memories.py
│   ├── mem0_cloud.py
│   └── mem0_oss.py
│
├── tests/
│   ├── test_chat_service.py
│   ├── test_memory_service.py
│   └── __init__.py
│
├── docker-compose.yml
├── requirements.txt
├── .env
└── README.md
```

### Directory Responsibilities

- `app/config.py` – Initializes Gemini and Mem0 configurations.
- `app/main.py` – Application entry point and service initialization.
- `app/cli/` – Handles command-line interaction.
- `app/services/chat_service.py` – Manages conversations, session history, memory retrieval, and Gemini responses.
- `app/services/memory_service.py` – Handles memory operations such as adding, searching, retrieving, and deleting memories.
- `examples/` – Contains separate Mem0 OSS, Cloud, and conversational examples.
- `tests/` – Contains unit tests for chat and memory services.

---

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.14
- Docker Desktop or Docker Engine
- Google AI API key
- Mem0 Cloud credentials (only for the Cloud implementation)

### 1. Clone the Repository

```bash
git clone https://github.com/muskanqed/memory-driven-agent.git

cd memory-driven-agent
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Activate it on Linux/macOS:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
```

Add the required Mem0 Cloud credentials if you intend to run the Cloud examples.

**Important:** Never commit API keys or `.env` files to GitHub.

### 5. Start Qdrant

For the Mem0 OSS implementation:

```bash
docker compose up -d
```

Verify that Qdrant is running:

```bash
docker compose ps
```

### 6. Run Mindforge

```bash
python -m app.main
```

---

## 💬 CLI Commands

Mindforge provides the following commands:

| Command | Description |
|---|---|
| `/memories` | View stored long-term memories |
| `/forget <id>` | Delete a specific memory |
| `/clear` | Delete all user memories and clear the current session |
| `/new` | Clear current conversation history without deleting long-term memories |
| `/exit` | Exit the application |

---

## 🧪 Testing

Mindforge uses pytest for unit testing.

### Testing Architecture

The tests use mocked dependencies to validate application logic without requiring live Gemini API calls or a running Qdrant instance.

```mermaid
flowchart TD
    PYTEST["pytest"] --> CHAT["Chat Service Tests"]
    PYTEST --> MEMORY["Memory Service Tests"]

    CHAT --> MOCKG["Mock Gemini Client"]
    CHAT --> MOCKM["Mock Memory Service"]

    MEMORY --> MOCKMEM["Mock Mem0 Client"]

    CHAT --> RESULTS["Assertions"]
    MEMORY --> RESULTS

    RESULTS --> PASS["Test Results"]
```

### Run Tests

Run all tests:

```bash
python -m pytest
```

Run tests with verbose output:

```bash
python -m pytest -v
```

### Test Coverage

The test suite covers:

- Memory creation and retrieval.
- User-specific memory filtering.
- Memory deletion.
- Conversation history management.
- Passing retrieved memories into Gemini prompts.
- Handling Gemini API failures.
- Graceful handling of memory retrieval and storage failures.
- User session isolation.

Tests use mocked dependencies to validate application logic without requiring paid API calls or a running Qdrant instance.

---

## 🔐 Environment Variables

| Variable | Description | Required |
|---|---|---|
| `GOOGLE_API_KEY` | Google Gemini API authentication | Yes |
| Mem0 Cloud credentials | Authentication for Mem0 Cloud | Only for Cloud implementation |

---

## 🚀 Future Improvements

- Persistent conversation history.
- Multi-user authentication.
- Web-based interface.
- Improved memory lifecycle and management.
- Conversation summarization.

---

## 📚 References

- [Mem0 Documentation](https://docs.mem0.ai/)
- [Google Gemini API Documentation](https://ai.google.dev/gemini-api/docs)
- [Qdrant Documentation](https://qdrant.tech/documentation/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [pytest Documentation](https://docs.pytest.org/)

---

**Mindforge — An AI assistant that remembers context beyond the conversation.**