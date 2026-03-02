#slide_generator.py
import json
from pathlib import Path
from templates.default_template import render_slide


# ---------- PATH SETUP ----------
BASE_DIR = Path(__file__).resolve().parent.parent

ASSETS_DIR = BASE_DIR / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
FONTS_DIR = ASSETS_DIR / "fonts"

BG_PATH = IMAGES_DIR / "bg.png"
LOGO_PATH = IMAGES_DIR / "logo_small.png"

FONTS = {
    "bold": FONTS_DIR / "Inter_18pt-Bold.ttf",
    "regular": FONTS_DIR / "Inter_18pt-Regular.ttf"
}


# ---------- CORE FUNCTION ----------
def generate_slides_for_topic(topic_folder: Path):
    """
    topic_folder example:
    data/1-tool-calling/
    """

    script_file = topic_folder / "script" / "slides.json"
    output_dir = topic_folder / "slides"

    if not script_file.exists():
        raise FileNotFoundError(f"slides.json not found in {script_file}")

    output_dir.mkdir(parents=True, exist_ok=True)

    # Load JSON
    with open(script_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    slides = data.get("slides", [])

    if not slides:
        raise ValueError("No slides found in JSON")

    # Generate each slide
    for idx, slide_data in enumerate(slides, start=1):
        output_path = output_dir / f"slide_{idx:02}.png"

        render_slide(
            bg_path=str(BG_PATH),
            logo_path=str(LOGO_PATH),
            output_path=str(output_path),
            data=slide_data,
            fonts={
                "bold": str(FONTS["bold"]),
                "regular": str(FONTS["regular"])
            },
            slide_index=idx,
            total_slides=len(slides)
        )


        print(f"🖼️  Generated: {output_path.name}")


# ---------- BATCH MODE (OPTIONAL) ----------
def generate_all_topics():
    data_dir = BASE_DIR / "data"

    for topic_folder in sorted(data_dir.iterdir()):
        if topic_folder.is_dir():
            print(f"\n📂 Processing: {topic_folder.name}")
            generate_slides_for_topic(topic_folder)


# ---------- CLI ENTRY ----------
if __name__ == "__main__":
    # Example: generate slides for the latest topic
    data_dir = BASE_DIR / "data"
    latest_topic = sorted(data_dir.iterdir())[-1]
    generate_slides_for_topic(latest_topic)