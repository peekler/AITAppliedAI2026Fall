import queue
import threading

import customtkinter as ctk

from ChatSession import ChatSession


MODELS = ["gemma3:4b", "gemma3:1b", "llama3.2:3b", "qwen3.5:4b"]
SYSTEM_PROMPT = "You are a friendly, concise assistant. Do not use emojis and finish the response with a question."


class ChatApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Applied AI - Local Chat")
        self.geometry("760x560")
        ctk.set_appearance_mode("system")      # "light", "dark" or "system"
        ctk.set_default_color_theme("blue")

        self.session = ChatSession(model=MODELS[0], system_prompt=SYSTEM_PROMPT)
        self.queue: queue.Queue = queue.Queue()   # worker -> UI thread

        # --- layout: 4 rows (toolbar, chat, stats, input), 2 columns --------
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

        # row 2: statistics label below the chatbox
        self.stats_label = ctk.CTkLabel(self, text="Tokens/s: -", anchor="w")
        self.stats_label.grid(row=2, column=0, columnspan=2, padx=10, pady=(0, 10),
                              sticky="w")

        # row 3: input + send button
        self.entry = ctk.CTkEntry(self, placeholder_text="Ask something and press Enter")
        self.entry.grid(row=3, column=0, padx=10, pady=(0, 10), sticky="ew")
        self.entry.bind("<Return>", lambda event: self.on_send())

        self.send_button = ctk.CTkButton(self, text="Send", width=80, command=self.on_send)
        self.send_button.grid(row=3, column=1, padx=10, pady=(0, 10))

        self.after(50, self.poll_queue)   # start polling the queue

        # --- helpers --------------------------------------------------------------

    def append_text(self, text: str) -> None:
        """Write into the read-only textbox and scroll to the end."""
        self.chat_box.configure(state="normal")
        self.chat_box.insert("end", text)
        self.chat_box.see("end")
        self.chat_box.configure(state="disabled")

    def set_busy(self, busy: bool) -> None:
        state = "disabled" if busy else "normal"
        self.send_button.configure(state=state)
        self.entry.configure(state=state)

    # --- event handlers (run on the UI thread) -------------------------------

    def on_model_change(self, choice: str) -> None:
        self.session.model = choice
        self.append_text(f"\n(model switched to {choice})\n")

    def on_clear(self) -> None:
        self.session.clear()
        self.chat_box.configure(state="normal")
        self.chat_box.delete("1.0", "end")
        self.chat_box.configure(state="disabled")
        self.stats_label.configure(text="Tokens/s: -")

    def on_send(self) -> None:
        user_text = self.entry.get().strip()
        if not user_text:
            return
        self.entry.delete(0, "end")
        self.append_text(f"\nYou: {user_text}\n\nAI: ")
        self.set_busy(True)
        # start the slow part on a worker thread
        threading.Thread(target=self.worker, args=(user_text,), daemon=True).start()

    def poll_queue(self) -> None:
        """UI thread: drain the queue, then schedule the next poll."""
        try:
            while True:
                item = self.queue.get_nowait()
                if item is None:              # sentinel: the answer is complete
                    self.append_text("\n")
                    self.set_busy(False)
                    tps = self.session.tokens_per_second()
                    if tps is not None:
                        self.stats_label.configure(text=f"Tokens/s: {tps:.2f}")
                else:
                    self.append_text(item)
        except queue.Empty:
            pass
        self.after(50, self.poll_queue)

    # --- worker (runs on a background thread) ---------------------------------

    def worker(self, user_text: str) -> None:
        try:
            for piece in self.session.stream_with_library(user_text):
                self.queue.put(piece)         # never touch widgets here
        except Exception as err:
            self.queue.put(f"\nError: {err}\n")
        finally:
            self.queue.put(None)              # tell the UI thread we are done   


if __name__ == "__main__":
    app = ChatApp()
    app.mainloop()
