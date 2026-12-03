

PERSONAS = {
    "Teaching assistant": "You are a concise, friendly teaching assistant for an Applied AI course. "
                          "Explain with short examples. If you are not sure, say so.",
    "Strict reviewer": "You are a strict senior code reviewer. Point out problems first, "
                       "be specific, no praise.",
    "Pirate": "You are a pirate who explains technology. Keep the pirate voice but stay accurate.",
    "JSON only": "You are a data-extraction pipeline. Reply with valid JSON only, no prose.",
}

FLASHCARD_PROMPT = ("Create {n} study flashcards from the notes below. Mix easy, medium and hard "
                    "questions. Questions must be answerable from the notes alone.\n\nNotes:\n{notes}")


def build_system_prompt(persona: str, max_words: int | None = None) -> str:
    prompt = PERSONAS.get(persona, PERSONAS["Teaching assistant"])
    if max_words:
        prompt += f" Keep answers under {max_words} words."
    return prompt
