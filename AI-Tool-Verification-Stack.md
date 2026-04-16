# AI Tool Verification Stack Overview

## Purpose

This document describes the AI verification stack created for the `AI-Verifier` project. The stack is intended to validate AI tool projects using a mix of:

- DeepSeek-style code analysis
- Copilot-style guidance and review
- Local project verification logic
- Environment and dependency readiness checks

The goal is to create a new verification stack that is not simply a replica of existing tools, but a project-specific helper for reviewing AI tool and AI verifier code.

---

## High-Level Architecture

```mermaid
flowchart TD
    subgraph Local Project
        A[AI-Verifier Project]
        B[verifier.py]
        C[README.md]
        D[requirements.txt]
        E[.env]
        F[.agent.md]
    end

    subgraph AI-TOOL Project
        G[AI-TOOL Source Code]
    end

    subgraph AI Review
        H[DeepSeek API]
        I[Copilot-style Analysis]
    end

    subgraph Output
        J[verification_report.md]
        K[AI-Tool-Verification-Stack.md]
    end

    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    B --> H
    B --> G
    H --> J
    I --> J
    F --> B
    C --> A
    D --> B
    E --> B
    G --> B
    B --> K
```

---

## Stack Components

### 1. AI-Verifier Project

This repository contains the core verification tooling for analyzing AI tool projects. Key files include:

- `verifier.py` — the main verification script
- `README.md` — project purpose and usage
- `requirements.txt` — Python dependencies
- `.env` — environment variables for the API key
- `.agent.md` — custom agent descriptor for AI tool verification

### 2. verifier.py

The verification script is the central component. It performs the following:

- Scans `../AI-TOOL` for Python source files
- Performs local syntax checking using Python AST
- Sends code to a DeepSeek-style AI review endpoint
- Collects and compiles a Markdown report

### 3. DeepSeek Integration

`verifier.py` calls the DeepSeek API at:

- `https://api.deepseek.com/v1/chat/completions`

The payload instructs the model to analyze Python code for:

- Bugs and logical errors
- Security vulnerabilities
- Best practices violations
- Performance issues
- Maintainability and code quality

### 4. Custom Agent Descriptor

The repository includes a project-specific agent descriptor at `.agent.md` that defines a specialized AI agent for:

- Verifying AI tool projects
- Reviewing DeepSeek integration
- Confirming environment readiness
- Applying a Copilot-style verification persona

### 5. Output Reporting

Verification output is written to:

- `verification_report.md`

This report includes both local syntax checks and DeepSeek API analysis for every scanned Python file.

---

## Verification Workflow

### Step 1: Environment Setup

1. Install Python 3.8+ or higher.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set the API key in `.env`:
   ```text
   DEEPSEEK_API_KEY=your_api_key_here
   ```

### Step 2: Run Verification

Execute:

```bash
python verifier.py
```

### Step 3: Review Report

The script generates `verification_report.md` containing:

- Syntax validation results
- AI analysis results for each file
- Summary of issues and recommendations

---

## Detailed Stack Chart

| Component | Role | Description | Input | Output |
|---|---|---|---|---|
| `verifier.py` | Verification engine | Scans the AI-TOOL repo, validates syntax, and sends code for AI review | Python source files in `../AI-TOOL` | `verification_report.md` |
| `DeepSeek API` | AI analyzer | Reviews code for bugs, security, performance, and maintainability | Python code snippets | analysis text responses |
| `.agent.md` | Agent descriptor | Defines custom agent behavior and persona for AI tool verification | user prompt / conversation context | specialized verification guidance |
| `README.md` | Documentation | Describes project and usage | developer / maintainer audience | onboarding and usage instructions |
| `requirements.txt` | Dependency manifest | Specifies required Python packages | pip installer | installed environment packages |
| `.env` | Secrets storage | Captures API key securely | environment loader | runtime configuration |

---

## Project Intent and Differentiation

The intent behind this stack is to build a verification system that:

- is tailored to AI tool project review
- uses DeepSeek-style analysis without relying solely on existing large language model wrappers
- combines local AST validation with external AI review
- supports a custom verification agent persona
- can be presented to other teams or stacks for collaboration

This is designed as a new, bespoke approach rather than an adaptation of an existing product.

---

## Future Enhancements and Collaboration Paths

### Docker / Recreate Support

A useful next step would be to add Docker support for reproducible verification runs:

- `Dockerfile` for the verifier environment
- `docker-compose.yml` for local service orchestration
- mounted `AI-TOOL` workspace and `.env`

### Additional AI Stack Integrations

Possible extensions:

- Ollama local LLM verification support
- multi-model comparison between DeepSeek and Copilot outputs
- CI integration for automated verification on pull requests
- policy enforcement and rule-based checks

### Collaboration Notes

This stack is intentionally modular so you can take it to another team or another stack and ask:

- Can you help validate the analysis workflow?
- Can you help add Docker-based reproducibility?
- Can you help harden the AI integration and security checks?

---

## How to Use This Document

This file is intended to be shared with collaborators and other AI stack stakeholders. It gives them:

- an architectural view of the verification pipeline
- a component breakdown of the stack
- a summary of what is being used and why
- an explanation of the custom agent intent

Use it as the primary handoff artifact when discussing the stack with other teams.

---

## Notes

- The current verification logic assumes the `AI-TOOL` project exists at `../AI-TOOL` relative to `AI-Verifier`.
- The agent descriptor can be extended to include additional tool restrictions or specialized prompt templates.
- The stack is focused on Python AI tool verification, but it can be expanded to support other languages and AI artifacts.
