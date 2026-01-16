# cline — small LangChain CLI agent starter

What this repo provides
- A minimal Python CLI that demonstrates two modes:
  - Safe REPL: send prompts directly to the LLM (no tools).
  - Agent mode: initialize a LangChain agent with two example tools (web search via SerpAPI and a Python REPL). Can run in "autonomous" mode.

Prerequisites
- Python 3.10+
- API keys:
  - OPENAI_API_KEY (required)
  - SERPAPI_API_KEY (optional; required for web search tool)
- Install dependencies (see requirements.txt)

Quick start
1. Copy `.env.example` to `.env` and set keys.
2. Create a venv and install:
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
3. Run the safe REPL (no tools):
   python cline.py
4. Run the agent (interactive/human-in-loop):
   python cline.py --agent
5. Run autonomous agent (agent can call tools automatically — be careful):
   python cline.py --agent --autonomous

Notes & safety
- Autonomous agent mode can perform web searches and run Python code locally (dangerous). Only run with trusted prompts and on a machine you control.
- This starter aims to be minimal. Extend by adding tools (GitHub, Google Drive, shell) and by implementing a robust human-in-loop approval UI.

If you want, I can:
- Add a “confirm each tool call” implementation.
- Add a Git/GitHub tools for repo operations.
- Dockerize the project or turn it into a persistent background agent.
- Harden safety (sandbox Python execution, rate limits, logs, and audit trail).