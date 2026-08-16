# DUST Architecture

## Core Principle

DUST is an independent AI system.

Its identity, runtime, memory, tools, orchestration, and policies are separate from the underlying AI model.

The model is a replaceable reasoning backend.

---

## High-Level Architecture

```text
User
  │
  ▼
DUST CLI
  │
  ▼
DUSTCore
  │
  ├── Runtime State
  ├── Events / Diagnostics
  ├── Component Manager
  │       │
  │       └── AIComponent
  │
  └── InferenceService
          │
          ▼
       Model Interface
          │
          ▼
       QwenModel
          │
          ▼
        Ollama
          │
          ▼
   Qwen3 8B Q4_K_M