import customtkinter as ctk
 
ctk.set_appearance_mode("system")
app = ctk.CTk()                      # the window
app.title("Hello")
app.geometry("400x200")
 
label = ctk.CTkLabel(app, text="Hello, Applied AI")
label.pack(pady=20)
 
button = ctk.CTkButton(app, text="Click me",
                       command=lambda: print("clicked"))
button.pack()
 
app.mainloop()