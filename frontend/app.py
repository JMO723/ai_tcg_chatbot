
import sys
from pathlib import Path

import gradio as gr

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "backend"))

from ai_agent import ask_ai

# Load custom CSS
CSS_PATH = Path(__file__).resolve().parent / "custom.css"


def respond(message, history):
    return ask_ai(message)


demo = gr.ChatInterface(
    fn=respond,
    chatbot=gr.Chatbot(
        elem_id="tcg-chatbot",
        height=650
    ),
    title="AI TCG Assistant",
    description=(
        "Search, explore, and learn about your "
        "favorite trading cards."
    ),
    examples=[
        "Tell me about Anger from Magic: The Gathering.",
        "Find the Pokemon card Charizard.",
        "Tell me about Nexus of Becoming."
    ]
)


if __name__ == "__main__":
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        inbrowser=True,
        css=CSS_PATH.read_text(encoding="utf-8")
    )
