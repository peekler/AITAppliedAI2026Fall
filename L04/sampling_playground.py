"""
Applied AI - Lecture 02
Demo: the sampling knobs: temperature, top_p, seed, num_predict, stop.

Run the same prompt with different options and compare the outputs.
"""

import ollama

MODEL = "gemma3:4b"
PROMPT = "Suggest a name for a study-assistant app for university students. Answer with the name only."


def ask(prompt: str, **options) -> str:
    response = ollama.chat(model=MODEL,
                           messages=[{"role": "user", "content": prompt}],
                           options=options)
    return response["message"]["content"].strip()


# --- DEMO 1: temperature --------------------------------------------------------

def demo_1_temperature():
    for temperature in (0.0, 0.0, 0.7, 0.7, 1.2, 1.2):
        print(f"temperature={temperature:<4} -> {ask(PROMPT, temperature=temperature)}")


# --- DEMO 2: seed makes sampling reproducible ---------------------------------

def demo_2_seed():
    for _ in range(3):
        print(f"temperature=0.9, seed=42 -> {ask(PROMPT, temperature=0.9, seed=42)}")


# --- DEMO 3: top_p, num_predict, stop ------------------------------------------

def demo_3_other_knobs():
    print("top_p=0.5      ->", ask(PROMPT, temperature=1.0, top_p=0.5))
    print("num_predict=5  ->", ask("Explain what a token is.", num_predict=5))
    print("stop=['.']     ->", ask("Explain what a token is in two sentences.", stop=["."]))


# --- DEMO 4: where does a factual answer start to drift? ----------------------

def demo_4_factual_drift():
    question = "In which year was the Aquincum Institute of Technology founded? Answer with the year only."
    for temperature in (0.0, 0.7, 1.5, 2.0):
        answers = [ask(question, temperature=temperature) for _ in range(3)]
        print(f"temperature={temperature:<4} -> {answers}")


if __name__ == "__main__":
    # demo_1_temperature()
    # demo_2_seed()
    # demo_3_other_knobs()
    demo_4_factual_drift()
