from pipelines.llm_pipeline import run_pipeline
from pipelines.slide_generator import generate_slides_for_topic
from pipelines.caption_pipeline import run_caption_pipeline

if __name__ == "__main__":
    topic_folder = run_pipeline()

    print(f"🎨 Generating slides for: {topic_folder.name}")
    generate_slides_for_topic(topic_folder)

    print(f"✍️ Generating captions for: {topic_folder.name}")
    run_caption_pipeline(topic_folder)
