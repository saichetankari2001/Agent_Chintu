from dotenv import load_dotenv

load_dotenv()

import gradio as gr
from agent import respond

demo = gr.ChatInterface(
    fn=respond,
    title="Agent_Chintu",
    description="A free, tool-using AI chat agent (web search, files, code execution).",
)

if __name__ == "__main__":
    demo.launch()
