# DUST Roadmap

## Vision

DUST is being built as an independent AI system with its own identity, runtime, memory, tools, reasoning, and model orchestration.

The underlying AI models are replaceable backends. DUST itself is the system.

---

# Current Progress

## v0.1 - Runtime + Local AI Foundation ✅

### Runtime Foundation
- OS-independent DUST core
- Runtime state machine
- Valid state-transition rules
- Runtime start/stop lifecycle
- Error state and recovery
- Error reason tracking
- Runtime event system
- Event history and event querying

### Component Architecture
- Component contract
- Component registration and lookup
- Component lifecycle orchestration
- Reverse-order shutdown
- Startup failure rollback
- Component failure tracking
- Component health states
- Runtime-controlled component lifecycle

### AI Foundation
- Provider-independent `Model` interface
- `AIComponent`
- `InferenceService`
- `InferenceMode`
- NORMAL inference mode
- DEEP inference mode
- Qwen3 model adapter
- Ollama local inference backend
- Qwen3 8B Q4_K_M local model
- Real local inference verified

### Application Layer
- DUST bootstrap/composition root
- Runnable DUST CLI
- Application entry point
- Runtime-controlled AI startup/shutdown
- Public `DUSTCore.ask()` API

### Testing
- Fast unit/component test suite
- Dedicated live integration test suite
- Real Qwen inference tests
- NORMAL and DEEP integration coverage
- Continuous Git checkpoints

Current verified test status:

- 61 normal/unit tests passing
- 2 live Qwen integration tests passing separately

---

# v0.1.5 - Identity, Context, Memory & Model Independence ⬅ NEXT

The purpose of v0.1.5 is to establish DUST as a distinct system identity before expanding its capabilities.

## Identity
- Create a dedicated DUST identity layer
- DUST remains the user-facing identity
- Explicitly separate DUST identity from the underlying model
- DUST knows that Qwen3 is the current reasoning backend
- DUST understands that the current model is temporary and replaceable
- Prevent accidental user-facing identification as Qwen or Ollama
- Preserve DUST identity when switching models

## Conversation Context
- Create structured conversation/session representation
- Store user and DUST messages
- Include relevant conversation history in model requests
- Support multi-turn conversations
- Preserve context during a running session
- Add tests for conversational recall

## Memory
### Short-term
- Session conversation memory
- Context management
- Context-window handling

### Persistent foundation
- Persistent `MemoryStore`
- Structured memory records
- Memory categories
- Memory metadata

### Selective memory
- Decide which information is worth remembering
- Avoid storing every conversation message
- Support future memory updates and deletion

### Retrieval
- Retrieve relevant memories when needed
- Inject relevant memories into inference context
- Keep memory retrieval separate from model identity

## Model Independence
- Prepare a model routing abstraction
- Support multiple model backends
- Allow model switching without changing DUST identity
- Support specialized local models
- Support future additional local/cloud backends
- Keep backend-specific behavior behind model adapters

---

# v0.2 - Reasoning, Tools & Model Routing

After DUST has a stable identity and conversation/memory foundation:

## Reasoning
- Better task decomposition
- Planning
- Multi-step reasoning
- Verification
- Self-checking
- Confidence estimation

## Tools
- Tool interface
- Tool registration
- Tool lifecycle
- Safe tool execution
- Tool results returned to the reasoning layer

## Model Routing
- Select models based on task requirements
- Fast model for simple tasks
- Strong reasoning model for complex tasks
- Specialized models for specific workloads
- Replaceable local backends

## Web / External Knowledge
- Web access layer
- Search/retrieval abstraction
- External knowledge integration
- Clear separation between trusted local knowledge and external information

---

# v0.3 - Advanced Memory & Intelligence

Possible areas:

- Semantic memory retrieval
- Embeddings
- Long-term user knowledge
- Memory consolidation
- Memory relevance scoring
- Experience/outcome tracking
- Better confidence and verification
- More advanced model routing
- Tool planning
- Autonomous task workflows

---

# v1.0 - Integrated DUST System

Target capabilities:

- Stable DUST identity
- Persistent memory
- Multi-turn reasoning
- Model routing
- Tool usage
- Verification
- Confidence estimation
- Local and optional online intelligence
- Robust recovery
- Strong observability
- Multiple model backends
- Mature user interaction layer

The exact v1.0 feature set will be refined as the system evolves.