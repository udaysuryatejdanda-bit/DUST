# DUST Changelog

This file records user-visible and architectural changes by development version.

---

## Unreleased

### Planned

- DUST identity layer
- Conversation context
- Session memory
- Persistent memory foundation
- Selective memory
- Memory retrieval
- Model routing foundation
- Multiple replaceable model backends

---

## v0.1 - Runtime and Local AI Foundation

### Added

- Initial DUST project structure
- OS-independent platform abstraction
- Windows platform adapter
- DUSTCore runtime
- Runtime state machine
- Runtime transition validation
- Runtime start/stop lifecycle
- Runtime error handling and recovery
- Runtime event diagnostics
- Component abstraction
- Component Manager
- Component health tracking
- Component startup rollback
- Component failure tracking
- Provider-independent Model interface
- AIComponent
- InferenceService
- NORMAL and DEEP inference modes
- QwenModel adapter
- Ollama local inference backend
- Qwen3 8B Q4_K_M integration
- DUST CLI
- Runnable application entry point
- Public DUSTCore.ask() API
- Dedicated Qwen integration tests

### Verified

- Real local Qwen inference
- Real AIComponent inference
- NORMAL inference
- DEEP inference
- Runtime-controlled AI lifecycle
- Fast unit test suite separated from live integration tests

---

## v0.1.5 - Identity, Context and Memory

### Planned

- Stable DUST identity independent of the active model
- Explicit awareness of the current model backend
- ConversationSession
- Multi-turn conversation context
- Persistent MemoryStore foundation
- Selective memory
- Memory retrieval
- Replaceable model backends
- Model routing foundation

### Identity principle

DUST is the system identity.

Qwen3 is the current reasoning backend.

Ollama is the current local inference runtime.

Changing the model must not change the DUST identity.

---

## Future

### v0.2

- Advanced reasoning
- Planning
- Verification
- Confidence estimation
- Tool system
- Model routing
- Web and external knowledge abstractions

### v0.3

- Advanced memory
- Semantic retrieval
- Embeddings
- Memory consolidation
- Experience tracking
- More advanced verification
- Autonomous workflows

### v1.0

Target direction:

- Stable DUST identity
- Persistent memory
- Multi-turn reasoning
- Model routing
- Tools
- Verification
- Confidence estimation
- Multiple model backends
- Local and optional online intelligence
- Mature user interaction
- Expandable architecture