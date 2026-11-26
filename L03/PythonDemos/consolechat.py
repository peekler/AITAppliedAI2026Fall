import ollama

class ChatSession:
    def __init__(self, model="gemma3:4b", system_prompt="", temperature=0.7, num_ctx=4096):
        self.model, self.temperature, self.num_ctx = model, temperature, num_ctx
        self.messages = [{"role": "system", "content": system_prompt}] if system_prompt else []
        self.last_stats = {}
 
    def stream_with_library(self, user_text: str):
        self.messages.append({"role": "user", "content": user_text})
        reply = ""
        stream = ollama.chat(model=self.model, messages=self.messages, stream=True,
                             options={"temperature": self.temperature, "num_ctx": self.num_ctx})
        for chunk in stream:
            piece = chunk["message"]["content"]
            reply += piece
            yield piece                                   # generator: hand out pieces
            if chunk.get("done"):
                self.last_stats = {"eval_count": chunk.get("eval_count"),
                                   "eval_duration_ns": chunk.get("eval_duration")}
        self.messages.append({"role": "assistant", "content": reply})

    def clear(self):
        self.messages = []
        self.last_stats = {}

session = ChatSession(model="gemma3:4b",
                      system_prompt="You are a concise teaching assistant.")
while True:
    user_text = input("You: ").strip()
    if user_text == "/exit":
        break
    if user_text == "/clear":
        session.clear(); continue
    if user_text.startswith("/model "):
        session.model = user_text.split(" ", 1)[1]; continue
    if user_text.startswith("/system "):
        session.set_system_prompt(user_text.split(" ", 1)[1]); continue
 
    print("AI: ", end="", flush=True)
    try:
        for piece in session.stream_with_library(user_text):
            print(piece, end="", flush=True)
    except Exception as err:
        print(f"\nError: {err}. Is Ollama running? Model pulled?")
    print("\n")
