"""
Applied AI - Lecture 02
Demo: structured output: from chatty text to validated Python objects.

1. The problem: a conversational answer breaks json.loads
2. JSON mode: format="json" guarantees valid JSON (but not your keys)
3. A pydantic schema: format=Model.model_json_schema() guarantees your structure
4. Flashcard generator: the seed of Assignment 1
"""

import json

import ollama
from pydantic import BaseModel, Field, ValidationError

MODEL = "gemma3:4b"

ABSTRACT = ("This paper introduces a new Transformer architecture for natural language "
            "processing that improves training speed by 20% while using less memory. "
            "We evaluate it on translation and summarization benchmarks.")


# --- DEMO 1: the problem --------------------------------------------------------

def demo_1_chatty_answer():
    prompt = f"Extract the title, whether it is AI related, and 3 key topics from this abstract as JSON:\n{ABSTRACT}"
    raw = ollama.chat(model=MODEL, messages=[{"role": "user", "content": prompt}])["message"]["content"]
    print("RAW ANSWER:\n", raw, "\n")
    try:
        json.loads(raw)
        print("json.loads worked (lucky this time)")
    except json.JSONDecodeError as err:
        print("json.loads FAILED:", err)


# --- DEMO 2: JSON mode ------------------------------------------------------------

def demo_2_json_mode():
    prompt = f"""Read the abstract and return a JSON object with exactly these keys:
"title" (string), "ai_related" (boolean), "key_topics" (list of strings).
No other text.

Abstract:
{ABSTRACT}"""
    response = ollama.chat(model=MODEL,
                           messages=[{"role": "user", "content": prompt}],
                           format="json",                      # grammar-constrained decoding
                           options={"temperature": 0})
    data = json.loads(response["message"]["content"])        # always valid JSON now
    print(json.dumps(data, indent=2))
    print("keys:", list(data.keys()), "<- valid JSON, but are these the keys we asked for?")


# --- DEMO 3: a schema with pydantic ------------------------------------------------

class PaperInfo(BaseModel):
    title: str
    ai_related: bool
    key_topics: list[str] = Field(min_length=1, max_length=5)


def extract_paper_info(abstract: str) -> PaperInfo:
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": f"Extract the paper information from this abstract:\n{abstract}"}],
        format=PaperInfo.model_json_schema(),                 # the exact structure is enforced
        options={"temperature": 0},
    )
    return PaperInfo.model_validate_json(response["message"]["content"])


def demo_3_pydantic_schema():
    info = extract_paper_info(ABSTRACT)
    print(type(info).__name__, "->", info)
    print("title:", info.title)
    print("topics:", ", ".join(info.key_topics))


# --- DEMO 4: flashcards from notes (Assignment 1 seed) -------------------------------

class Flashcard(BaseModel):
    question: str
    answer: str
    difficulty: str = Field(pattern="^(easy|medium|hard)$")


class FlashcardSet(BaseModel):
    topic: str
    cards: list[Flashcard] = Field(min_length=3, max_length=8)


NOTES = """Ollama runs open-weight models locally and exposes a REST API on port 11434.
Models are stored as quantized GGUF files; the default tags are 4-bit.
The /api/chat endpoint takes a list of messages with roles and streams the answer
as one JSON object per line. The last chunk has done=true and token statistics."""


def generate_flashcards(notes: str, n: int = 5, retries: int = 2) -> FlashcardSet:
    prompt = (f"Create {n} study flashcards from the notes below. Mix easy, medium and hard "
              f"questions. Questions must be answerable from the notes alone.\n\nNotes:\n{notes}")
    for attempt in range(retries + 1):
        response = ollama.chat(model=MODEL,
                               messages=[{"role": "user", "content": prompt}],
                               format=FlashcardSet.model_json_schema(),
                               options={"temperature": 0.3})
        try:
            return FlashcardSet.model_validate_json(response["message"]["content"])
        except ValidationError as err:
            print(f"attempt {attempt + 1} failed validation: {err.errors()[0]['msg']}; retrying")
    raise RuntimeError("could not get a valid flashcard set")


def demo_4_flashcards():
    cards = generate_flashcards(NOTES)
    print(f"Topic: {cards.topic}")
    for i, c in enumerate(cards.cards, 1):
        print(f"{i}. [{c.difficulty}] Q: {c.question}\n   A: {c.answer}")


if __name__ == "__main__":
    # demo_1_chatty_answer()
    # demo_2_json_mode()
    demo_3_pydantic_schema()
    # demo_4_flashcards()
