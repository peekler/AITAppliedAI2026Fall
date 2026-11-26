"""
Applied AI - Lecture 02
Demo: how do you know the output is good? A tiny evaluation harness.

1. A golden set: inputs with expected answers
2. Deterministic checks: schema valid, field equals expected -> accuracy
3. LLM-as-a-judge: a model grades free text against a rubric
"""

import time

import ollama
from pydantic import BaseModel

from structured_output import extract_paper_info

MODEL = "gemma3:4b"

# --- 1. golden set: abstract -> expected ai_related --------------------------------

GOLDEN = [
    ("We propose a new attention mechanism that reduces the memory footprint of Transformer models.", True),
    ("This study measures the thermal conductivity of copper alloys at cryogenic temperatures.", False),
    ("We fine-tune a small language model to classify customer support tickets with 92% accuracy.", True),
    ("A survey of medieval trade routes between Venice and the Ottoman Empire.", False),
    ("Our convolutional network detects early-stage tumors in mammography images.", True),
    ("We analyze the impact of minimum wage changes on employment in rural regions.", False),
    ("A reinforcement learning agent learns to balance a robotic arm in simulation.", True),
    ("The paper describes a new synthesis route for biodegradable polyesters.", False),
    ("We benchmark vector databases for retrieval-augmented generation workloads.", True),
    ("Field observations of migratory bird populations along the Danube, 2019 to 2024.", False),
]


# --- 2. deterministic evaluation ------------------------------------------------------

def demo_1_accuracy():
    correct, failures = 0, 0
    start = time.time()
    for abstract, expected in GOLDEN:
        try:
            info = extract_paper_info(abstract)            # schema-validated or raises
        except Exception as err:
            failures += 1
            print("SCHEMA FAIL:", err)
            continue
        ok = info.ai_related == expected
        correct += ok
        print(f"{'OK ' if ok else 'BAD'}  expected={expected!s:<5} got={info.ai_related!s:<5}  {abstract[:60]}...")
    n = len(GOLDEN)
    print(f"\naccuracy = {correct}/{n} = {correct / n:.0%}   schema failures = {failures}   "
          f"time = {time.time() - start:.1f}s for {n} calls")


# --- 3. LLM-as-a-judge -----------------------------------------------------------------

class Grade(BaseModel):
    score: int          # 1 to 5
    reason: str


JUDGE_PROMPT = """You are a strict grader. Rate the SUMMARY of the SOURCE on a 1 to 5 scale:
5 = faithful, complete, concise; 3 = mostly right with omissions; 1 = wrong or invented facts.
Give a one-sentence reason.

SOURCE:
{source}

SUMMARY:
{summary}"""


def judge(source: str, summary: str) -> Grade:
    response = ollama.chat(model=MODEL,
                           messages=[{"role": "user", "content": JUDGE_PROMPT.format(source=source, summary=summary)}],
                           format=Grade.model_json_schema(),
                           options={"temperature": 0})
    return Grade.model_validate_json(response["message"]["content"])


def demo_2_llm_as_judge():
    source = ("Ollama runs open-weight models locally and exposes a REST API on port 11434. "
              "Models are stored as quantized GGUF files; the default tags are 4-bit.")
    summaries = {
        "good":     "Ollama serves local open-weight models through a REST API on port 11434, storing them as 4-bit GGUF files.",
        "partial":  "Ollama runs models locally.",
        "invented": "Ollama is a cloud service that charges per token and requires an NVIDIA GPU.",
    }
    for name, summary in summaries.items():
        g = judge(source, summary)
        print(f"{name:<9} score={g.score}  reason: {g.reason}")


if __name__ == "__main__":
    demo_1_accuracy()
    # demo_2_llm_as_judge()
