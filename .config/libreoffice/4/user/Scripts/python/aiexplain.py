# -*- coding: utf-8 -*-
# aiexplain.py
import os
import subprocess
import uno

# ------------------------------------------------------------------
# CONFIG — change MODEL to whichever provider you want.
#   OpenAI:   "gpt-4o-mini", "gpt-4o", ...
#   Gemini:   "gemini-2.5-flash", "gemini-2.5-pro", ...
#   Ollama:   "ollama/llama3" (requires `ollama` + `llm-ollama` plugin)
#   DeepSeek: "deepseek-chat"
# ------------------------------------------------------------------
MODEL = "deepseek-chat"
LLM = os.path.expanduser("~/.local/bin/llm")

SYSTEM_PROMPT = "Concisely explain what the selected text means in plain language."


def _show_message(doc, title, msg):
    ctx = uno.getComponentContext()
    smgr = ctx.ServiceManager
    toolkit = smgr.createInstanceWithContext("com.sun.star.awt.Toolkit", ctx)
    msgbox = toolkit.createMessageBox(
        doc.getCurrentController().getFrame().getContainerWindow(),
        uno.Enum("com.sun.star.awt.MessageBoxType", "MESSAGEBOX"),
        1,
        title,
        msg,
    )
    msgbox.execute()


def explain_selection(*args):
    """Ask the configured AI to explain the current Writer selection."""
    doc = XSCRIPTCONTEXT.getDocument()

    try:
        selected_text = doc.getCurrentSelection().getByIndex(0).getString()
    except Exception:
        selected_text = ""

    if not selected_text or not selected_text.strip():
        _show_message(doc, "AI Explain", "No text selected.")
        return

    prompt = SYSTEM_PROMPT + "\n\nSelected text:\n" + selected_text

    env = dict(os.environ)
    env.setdefault("HOME", os.path.expanduser("~"))

    try:
        result = subprocess.run(
            [LLM, "-m", MODEL, prompt],
            capture_output=True,
            text=True,
            env=env,
            timeout=120,
        )
    except FileNotFoundError:
        _show_message(doc, "AI Explain", f"llm CLI not found at {LLM}")
        return
    except subprocess.TimeoutExpired:
        _show_message(doc, "AI Explain", "AI request timed out.")
        return

    if result.returncode != 0:
        _show_message(doc, "AI Explain", "AI error:\n" + (result.stderr or "").strip())
        return

    _show_message(doc, "AI Explain", result.stdout.strip())


g_exportedScripts = (explain_selection,)
