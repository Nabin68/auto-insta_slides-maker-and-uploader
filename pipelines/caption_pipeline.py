# caption_pipeline.py

import json
from pathlib import Path
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_cohere import ChatCohere

load_dotenv()

# ---------- CONFIG ----------
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# ---------- PROMPTS ----------

INSTAGRAM_PROMPT = PromptTemplate(
    template="""
You are a professional Instagram content writer for an AI education page called AIUNDERHOOD.

Topic: {topic}

Context (slide content summary):
{summary}

TASK:
- Write an engaging Instagram caption
- Hook in first 1–2 lines
- Simple, punchy, curiosity-driven
- Emojis allowed but minimal
- End with a soft CTA (save, follow, share)
- Add 8–12 relevant AI hashtags

FORMAT:
- Plain text only
- No quotes
- No markdown
""",
    input_variables=["topic", "summary"],
)

LINKEDIN_PROMPT = PromptTemplate(
    template="""
You are writing a LinkedIn post for an AI education brand called AIUNDERHOOD.

Topic: {topic}

Context (slide content summary):
{summary}

TASK:
- Professional but engaging tone
- Start with a strong insight or question
- Explain why this topic matters in real-world AI
- Short paragraphs (LinkedIn style)
- End with a thoughtful CTA (discussion / follow)

FORMAT:
- Plain text only
- No emojis
- No hashtags in the middle
- Add 3–5 hashtags at the end
""",
    input_variables=["topic", "summary"],
)

# ---------- HELPERS ----------

def load_slide_summary(slides_json_path: Path) -> str:
    """
    Create a compact textual summary from slides.json
    used as context for caption generation.
    """
    data = json.loads(slides_json_path.read_text(encoding="utf-8"))
    slides = data.get("slides", [])

    lines = []
    for slide in slides:
        title = slide.get("title", "")
        subtitle = slide.get("subtitle", "")
        lines.append(f"- {title}: {subtitle}")

    return "\n".join(lines)

# ---------- CORE LOGIC ----------

def generate_captions(topic_folder: Path):
    print(f"✍️  Generating captions for: {topic_folder.name}")

    script_path = topic_folder / "script" / "slides.json"
    if not script_path.exists():
        raise FileNotFoundError("slides.json not found for caption generation")

    captions_dir = topic_folder / "captions"
    captions_dir.mkdir(exist_ok=True)

    # Extract clean topic name
    topic = topic_folder.name.split(".", 1)[1].replace("-", " ").title()
    summary = load_slide_summary(script_path)

    llm = ChatCohere(
        model="command-a-03-2025",
        temperature=0.5
    )

    # ---------- Instagram ----------
    ig_prompt = INSTAGRAM_PROMPT.format(
        topic=topic,
        summary=summary
    )
    ig_response = llm.invoke(ig_prompt).content.strip()
    (captions_dir / "instagram.txt").write_text(ig_response, encoding="utf-8")

    # ---------- LinkedIn ----------
    li_prompt = LINKEDIN_PROMPT.format(
        topic=topic,
        summary=summary
    )
    li_response = llm.invoke(li_prompt).content.strip()
    (captions_dir / "linkedin.txt").write_text(li_response, encoding="utf-8")

    print("✅ Captions saved:")
    print("   • instagram.txt")
    print("   • linkedin.txt")

# ---------- PUBLIC ENTRY POINT ----------

def run_caption_pipeline(topic_folder: Path):
    """
    Public entry point.
    This mirrors run_pipeline() and slide generation behavior.
    """
    generate_captions(topic_folder)
