import queue
import threading

import customtkinter as ctk

MODELS = ["gemma3:4b", "gemma3:1b", "llama3.2:3b", "qwen3.5:4b"]
SYSTEM_PROMPT = "You are a friendly, concise assistant."

class ChatApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Applied AI - Local Chat")
        self.geometry("760x560")
        ctk.set_appearance_mode("system")      # "light", "dark" or "system"
        ctk.set_default_color_theme("blue")

        # self.session = ChatSession(model=MODELS[0], system_prompt=SYSTEM_PROMPT)
        self.queue: queue.Queue = queue.Queue()   # worker -> UI thread

        # --- layout: 3 rows (toolbar, chat, input), 2 columns ---------------
        self.grid_columnconfigure(0, weight=1)   # the wide column grows
        self.grid_rowconfigure(1, weight=1)      # the chat row grows

        # row 0: toolbar
        self.model_menu = ctk.CTkOptionMenu(self, values=MODELS,
                                            command=self.on_model_change)
        self.model_menu.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        self.clear_button = ctk.CTkButton(self, text="Clear", width=80,
                                          command=self.on_clear)
        self.clear_button.grid(row=0, column=1, padx=10, pady=10)

        # row 1: chat history (read-only textbox)
        self.chat_box = ctk.CTkTextbox(self, wrap="word", font=("Helvetica", 14))
        self.chat_box.grid(row=1, column=0, columnspan=2, padx=10, pady=(0, 10),
                           sticky="nsew")
        self.chat_box.configure(state="disabled")

        # row 2: input + send button
        self.entry = ctk.CTkEntry(self, placeholder_text="Ask something and press Enter")
        self.entry.grid(row=2, column=0, padx=10, pady=(0, 10), sticky="ew")
        self.entry.bind("<Return>", lambda event: self.on_send())

        self.send_button = ctk.CTkButton(self, text="Send", width=80, command=self.on_send)
        self.send_button.grid(row=2, column=1, padx=10, pady=(0, 10))

        self.after(50, self.poll_queue)   # start polling the queue

    # --- helpers --------------------------------------------------------------

    def append_text(self, text: str) -> None:
        print("append")

    def set_busy(self, busy: bool) -> None:
        print("busy")

    # --- event handlers (run on the UI thread) -------------------------------

    def on_model_change(self, choice: str) -> None:
        print("model change")

    def on_clear(self) -> None:
        print("clear")

    def on_send(self) -> None:
        print("send")

    def poll_queue(self) -> None:
       print("queue")
       self.after(50, self.poll_queue)

    def worker(self, user_text: str) -> None:
        print("worker")
        


if __name__ == "__main__":
    app = ChatApp()
    app.mainloop() #opens the window .. starts the UI loop..