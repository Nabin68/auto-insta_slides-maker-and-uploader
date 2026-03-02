from pydantic import BaseModel, Field
from typing import List


class SlideContent(BaseModel):
    key: str = Field(..., example="Tool call")
    value: str = Field(..., example="The model can ask another tool.")


class Slide(BaseModel):
    title: str
    subtitle: str
    content: List[SlideContent]
    next: str


class SlideDeck(BaseModel):
    topic: str
    slides: List[Slide]
