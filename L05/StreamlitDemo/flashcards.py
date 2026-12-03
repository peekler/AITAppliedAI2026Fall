
import ollama
from pydantic import BaseModel, Field, ValidationError

from prompts import FLASHCARD_PROMPT


class Flashcard(BaseModel):
    question: str
    answer: str
    difficulty: str = Field(pattern="^(easy|medium|hard)$")


class FlashcardSet(BaseModel):
    topic: str
    cards: list[Flashcard] = Field(min_length=3, max_length=10)


def generate_flashcards(notes: str, model: str = "gemma3:4b", n: int = 5,
                        retries: int = 2) -> FlashcardSet:
    prompt = FLASHCARD_PROMPT.format(n=n, notes=notes)
    last_error = None
    for _ in range(retries + 1):
        response = ollama.chat(model=model,
                               messages=[{"role": "user", "content": prompt}],
                               format=FlashcardSet.model_json_schema(),
                               options={"temperature": 0.3})
        try:
            return FlashcardSet.model_validate_json(response["message"]["content"])
        except ValidationError as err:
            last_error = err
    raise RuntimeError(f"could not get a valid flashcard set: {last_error}")
