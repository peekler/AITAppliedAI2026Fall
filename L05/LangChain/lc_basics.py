
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnableParallel
from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field

llm = ChatOllama(model="gemma3:4b", temperature=0.3)


# --- DEMO 1: the smallest chain: prompt | model | parser -----------------------

def demo_1_lcel():
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a concise teaching assistant."),
        ("human", "Explain {topic} in two sentences."),
    ])
    chain = prompt | llm | StrOutputParser()           # every piece is a Runnable
    print(chain.invoke({"topic": "the context window"}))

    print("\n--- streamed ---")
    for piece in chain.stream({"topic": "temperature"}):
        print(piece, end="", flush=True)
    print()


# --- DEMO 2: two prompts chained: joke -> translation ---------------------------------

def demo_2_two_step():
    joke = ChatPromptTemplate.from_template("Tell a one-sentence joke about {topic}.")
    translate = ChatPromptTemplate.from_template("Translate to Hungarian, reply with the translation only:\n{text}")
    chain = (joke | llm | StrOutputParser()
             | {"text": lambda x: x}                  # rename the output for the next prompt
             | translate | llm | StrOutputParser())
    print(chain.invoke({"topic": "vector databases"}))


# --- DEMO 3: parallel branches, then combine ------------------------------------------

def demo_3_parallel():
    keywords = ChatPromptTemplate.from_template("List 5 technical keywords from this text, comma separated:\n{text}") | llm | StrOutputParser()
    summary = ChatPromptTemplate.from_template("Summarize this text in one sentence for a beginner:\n{text}") | llm | StrOutputParser()
    combine = ChatPromptTemplate.from_template(
        "Summary: {summary}\nKeywords: {keywords}\nWrite a two-sentence tweet promoting this.") | llm | StrOutputParser()

    chain = RunnableParallel(keywords=keywords, summary=summary) | combine    # both branches run concurrently
    text = ("Transformers use self-attention to weigh parts of the input, which lets them process "
            "sequences in parallel instead of token by token like recurrent networks.")
    print(chain.invoke({"text": text}))


# --- DEMO 4: plain Python inside a chain --------------------------------------------------

def clean_input(messy: str) -> dict:
    cleaned = " ".join(messy.strip().lower().split())
    print(f"[python] cleaned: {cleaned!r}")
    return {"question": cleaned}


def count_words(text: str) -> str:
    return f"{text}\n\n[python] {len(text.split())} words"


def demo_4_lambda():
    prompt = ChatPromptTemplate.from_template("Answer in one sentence: {question}")
    chain = RunnableLambda(clean_input) | prompt | llm | StrOutputParser() | RunnableLambda(count_words)
    print(chain.invoke("   WhAt   IS a   vector  DATABASE ???  "))


# --- DEMO 5: fallbacks: a backup model when the primary fails -----------------------------

def demo_5_fallbacks():
    primary = ChatOllama(model="model-that-does-not-exist")
    backup = ChatOllama(model="gemma3:1b")
    prompt = ChatPromptTemplate.from_template("Explain {topic} in one sentence.")
    chain = (prompt | primary | StrOutputParser()).with_fallbacks([prompt | backup | StrOutputParser()])
    print(chain.invoke({"topic": "HNSW indexes"}))


# --- DEMO 6: structured output through the model ----------------------------------------------

class PaperInfo(BaseModel):
    title: str
    ai_related: bool
    key_topics: list[str] = Field(min_length=1, max_length=5)


def demo_6_structured():
    structured_llm = llm.with_structured_output(PaperInfo)        # schema enforced by the provider
    info = structured_llm.invoke("Extract the paper info: This paper introduces a faster Transformer "
                                 "for translation and summarization benchmarks.")
    print(type(info).__name__, info)


if __name__ == "__main__":
    # demo_1_lcel()
    # demo_2_two_step()
    demo_3_parallel()
    # demo_4_lambda()
    # demo_5_fallbacks()
    # demo_6_structured()
