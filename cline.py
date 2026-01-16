#!/usr/bin/env python3
"""
cline.py - minimal CLI using LangChain.

Modes:
- Default: Safe REPL. Sends your input directly to the LLM (no tools).
- --agent: Uses a LangChain agent with two tools: web search (SerpAPI) and Python REPL.
- --autonomous: If used with --agent, allows the agent to execute tool calls without asking.

This is a starter. Adjust tools and safeguards before using with untrusted prompts.
"""
import os
import argparse
from dotenv import load_dotenv

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")
AUTONOMOUS_DEFAULT = os.getenv("AUTONOMOUS", "0") in ("1", "true", "True")

if not OPENAI_API_KEY:
    print("ERROR: Set OPENAI_API_KEY in your environment (.env). Exiting.")
    raise SystemExit(1)

def simple_repl(llm):
    print("Safe REPL — send prompts to the LLM. Type 'exit' to quit.")
    while True:
        prompt = input("\nYou: ").strip()
        if prompt.lower() in ("exit", "quit"):
            break
        try:
            resp = llm(prompt)  # basic call to the LLM model
            print("\nLLM:", resp)
        except Exception as e:
            print("LLM call error:", e)

def agent_mode(llm, autonomous=False):
    from langchain.agents import initialize_agent, AgentType, Tool
    from langchain.tools.python.tool import PythonREPLTool
    from langchain.utilities import SerpAPIWrapper

    tools = []

    # Python REPL tool (runs small python snippets; be careful)
    python_tool = PythonREPLTool()
    tools.append(
        Tool(
            name="python",
            func=python_tool.run,
            description="Execute Python code. Input should be Python code. Use for calculations or inspecting local files."
        )
    )

    # SerpAPI web search tool (if key available)
    if SERPAPI_API_KEY:
        serp = SerpAPIWrapper(serpapi_api_key=SERPAPI_API_KEY)
        tools.append(
            Tool(
                name="search",
                func=serp.run,
                description="Web search. Useful for up-to-date information and facts."
            )
        )
    else:
        print("Warning: SERPAPI_API_KEY not set — search tool disabled.")

    print("Initializing agent with tools:", [t.name for t in tools])
    agent = initialize_agent(
        tools,
        llm,
        agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
        verbose=True,
    )

    print("Agent ready. Type tasks. Type 'exit' to quit.")
    while True:
        task = input("\nTask> ").strip()
        if task.lower() in ("exit", "quit"):
            break

        if not autonomous:
            # Simple human-in-loop: ask for confirmation before running the agent
            print("\n== Plan request (preview) ==")
            # Request a short plan from the LLM (not the agent) so the user can confirm.
            plan_prompt = f"Create a short numbered plan (3-6 steps) to accomplish this task, without executing anything:\n\nTask: {task}\n\nPlan:"
            try:
                plan = llm(plan_prompt)
                print(plan)
            except Exception as e:
                print("Failed to create plan:", e)
                continue

            do_it = input("\nExecute? [y,N] ").strip().lower()
            if do_it not in ("y", "yes"):
                print("Cancelled.")
                continue

        # Execute the task with the agent (may call tools)
        try:
            result = agent.run(task)
            print("\nAgent result:\n", result)
        except Exception as e:
            print("Agent execution error:", e)

def main():
    parser = argparse.ArgumentParser(description="cline - LangChain CLI starter")
    parser.add_argument("--agent", action="store_true", help="Use LangChain agent with tools")
    parser.add_argument("--autonomous", action="store_true", help="If used with --agent, let the agent run without manual confirmations (dangerous)")
    args = parser.parse_args()

    # Choose a Chat LLM (ChatOpenAI) — adjust model args as needed for your account
    from langchain.chat_models import ChatOpenAI
    # Create a simple callable wrapper that returns text from the chat model.
    llm = ChatOpenAI(temperature=0)

    # Provide a tiny wrapper so calling llm(prompt) returns string
    def llm_call(prompt: str) -> str:
        # ChatOpenAI implements __call__(prompt) which returns an LLMResult-like object in some versions.
        # We try to use the simple string interface; if your langchain version differs, adapt accordingly.
        try:
            out = llm(prompt)
            # If returned as an object with .content or .generations, try common fields:
            if isinstance(out, str):
                return out
            # Chat models often return an object; try to extract text safely:
            if hasattr(out, "content"):
                return out.content
            if hasattr(out, "generations"):
                gens = out.generations
                if isinstance(gens, list) and len(gens) and hasattr(gens[0], "text"):
                    return gens[0].text
                if isinstance(gens, list) and len(gens) and hasattr(gens[0], "message"):
                    return gens[0].message.content
            # Fallback to string conversion
            return str(out)
        except TypeError:
            # Some langchain versions expect messages or a PromptTemplate — try simple call
            return str(out)

    # Replace llm variable with callable
    llm_callable = llm_call

    if args.agent:
        agent_mode(llm_callable, autonomous=args.autonomous or AUTONOMOUS_DEFAULT)
    else:
        simple_repl(llm_callable)

if __name__ == "__main__":
    main()