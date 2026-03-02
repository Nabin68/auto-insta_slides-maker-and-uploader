#llm_pipeline.py

import os
import json
import re
from pathlib import Path
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableLambda
from langgraph.graph import StateGraph

from pipelines.json_validator import SlideDeck
from langchain_cohere import ChatCohere
from dotenv import load_dotenv

load_dotenv()


# ---------- CONFIG ----------
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
COUNTER_FILE = BASE_DIR / "counter.txt"


# ---------- HELPERS ----------
def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")

def get_next_topic():
    topics_file = BASE_DIR / "topics.txt"

    if not topics_file.exists():
        raise FileNotFoundError("topics.txt not found")

    topics = [
        line.strip()
        for line in topics_file.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    if not COUNTER_FILE.exists():
        COUNTER_FILE.write_text("0")

    current = int(COUNTER_FILE.read_text().strip())

    if current >= len(topics):
        raise RuntimeError("All topics already processed")

    topic = topics[current]
    COUNTER_FILE.write_text(str(current + 1))

    return topic



def create_topic_folder(index: int, topic: str) -> Path:
    folder_name = f"{index}.{slugify(topic)}"
    path = DATA_DIR / folder_name / "script"
    path.mkdir(parents=True, exist_ok=True)
    return path


# ---------- LLM PROMPT ----------
parser = PydanticOutputParser(pydantic_object=SlideDeck)

PROMPT = PromptTemplate(
    template="""
You are creating an Instagram carousel for an AI education page called AIUNDERHOOD.

Topic: {topic}

VERY IMPORTANT SLIDE STRUCTURE:

1. The FIRST slide must be a HOOK / INTRO slide.
   - Do NOT use labels like "Introduction", "Topic Overview", or "Why it matters"
   - Start with a bold question, surprising claim, or contradiction
   - Explain WHAT the topic is about at a very high level
   - Focus on curiosity and relevance, not explanation
   - Maximum 3 short content points
   - No technical depth on the first slide

2. Slides 2 onward should explain the topic step-by-step.
   - Core concepts
   - Simple explanations
   - Examples or analogies
   - Why it matters in practice

CONTENT RULES:
- Keep text short, punchy, and readable on mobile
- Prefer phrases over long sentences
- Avoid academic or lecture-style wording
- Sound confident, clear, and engineer-first

STRUCTURE RULES:
- Generate 6 to 10 slides total
- Each slide must have:
  - title
  - subtitle
  - content (list of key-value explanations)
  - next (what concept comes next)
- Keep information accurate and grounded
- Output ONLY valid JSON
- Follow this schema exactly:
{format_instructions}
""",
    input_variables=["topic"],
    partial_variables={"format_instructions": parser.get_format_instructions()},
)




# ---------- GRAPH STATE ----------
class PipelineState(dict):
    topic: str
    result: dict


# ---------- GRAPH NODES ----------
def generate_slides(state: PipelineState):
    llm = ChatCohere(
        model="command-a-03-2025",
        temperature=0.4
    )

    prompt = PROMPT.format(topic=state["topic"])

    response = llm.invoke(prompt)

    try:
        parsed = parser.parse(response.content)
    except Exception as e:
        raise RuntimeError(
            f"JSON parsing failed.\nLLM output:\n{response.content}"
        ) from e

    return {"result": parsed.dict()}



def save_json(state: PipelineState):
    current_index = int(COUNTER_FILE.read_text().strip())
    topic = state["topic"]

    script_path = create_topic_folder(current_index, topic)
    output_file = script_path / "slides.json"

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(state["result"], f, indent=2)

    print(f"✅ Saved script at: {output_file}")
    return state


# ---------- BUILD GRAPH ----------
graph = StateGraph(PipelineState)

graph.add_node("generate", generate_slides)
graph.add_node("save", save_json)

graph.set_entry_point("generate")
graph.add_edge("generate", "save")

pipeline = graph.compile()


# ---------- PUBLIC FUNCTION ----------
def run_pipeline():
    topic = get_next_topic()
    print(f"🧠 Generating script for: {topic}")
    result = pipeline.invoke({"topic": topic})
    current_index = int(COUNTER_FILE.read_text().strip())
    folder_name = f"{current_index}.{slugify(topic)}"
    return DATA_DIR / folder_name

