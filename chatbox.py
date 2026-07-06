import tkinter as tk
from tkinter import messagebox
import random
from datetime import datetime

class ChatBotApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Professional Chatbot")
        self.root.geometry("900x700")
        self.root.configure(bg="#0F172A")

        self.build_ui()
        self.show_welcome()

    def build_ui(self):
        header = tk.Frame(self.root, bg="#111827", height=80)
        header.pack(fill="x")

        avatar = tk.Label(header, text="🤖", font=("Segoe UI Emoji", 28), bg="#111827", fg="white")
        avatar.pack(side="left", padx=20)

        info_frame = tk.Frame(header, bg="#111827")
        info_frame.pack(side="left")

        bot_name = tk.Label(info_frame, text="Pro ChatBot", font=("Segoe UI", 16, "bold"), bg="#111827", fg="white")
        bot_name.pack(anchor="w")

        status = tk.Label(info_frame, text="● Online", font=("Segoe UI", 10), bg="#111827", fg="#10B981")
        status.pack(anchor="w")

        button_frame = tk.Frame(header, bg="#111827")
        button_frame.pack(side="right", padx=20)

        clear_btn = tk.Button(button_frame, text="Clear Chat", command=self.clear_chat, bg="#3B82F6", fg="white", font=("Segoe UI", 10))
        clear_btn.pack(side="left", padx=5)

        exit_btn = tk.Button(button_frame, text="Exit", command=self.root.quit, bg="#EF4444", fg="white", font=("Segoe UI", 10))
        exit_btn.pack(side="left", padx=5)

        self.chat_canvas = tk.Canvas(self.root, bg="#0F172A", highlightthickness=0)
        self.chat_canvas.pack(fill="both", expand=True, padx=15, pady=10)

        self.chat_frame = tk.Frame(self.chat_canvas, bg="#0F172A")
        self.chat_canvas.create_window((0, 0), window=self.chat_frame, anchor="nw")

        self.chat_frame.bind("<Configure>", lambda e: self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all")))

        bottom = tk.Frame(self.root, bg="#0F172A", height=80)
        bottom.pack(fill="x", padx=15, pady=10)

        self.entry = tk.Entry(bottom, font=("Segoe UI", 13), bg="#1E293B", fg="white", insertbackground="white", bd=0)
        self.entry.pack(side="left", fill="x", expand=True, ipady=12, padx=(0, 10))
        self.entry.bind("<Return>", lambda event: self.send_message())

        self.send_btn = tk.Button(bottom, text="Send", command=self.send_message, bg="#10B981", fg="white", font=("Segoe UI", 12, "bold"), bd=0)
        self.send_btn.pack(side="right", ipadx=20, ipady=10)

    def show_welcome(self):
        self.root.after(500, lambda: self.add_message("bot", "Welcome! I am your professional chatbot assistant."))

    def get_time(self):
        return datetime.now().strftime("%H:%M")

    def save_history(self, sender, message):
        with open("chat_history.txt", "a", encoding="utf-8") as file:
            file.write(f"[{self.get_time()}] {sender}: {message}\n")

    def add_message(self, sender, message):
        outer = tk.Frame(self.chat_frame, bg="#0F172A")
        outer.pack(fill="x", pady=8, padx=10)

        time_label = tk.Label(outer, text=self.get_time(), font=("Segoe UI", 8), bg="#0F172A", fg="gray")
        time_label.pack(anchor="e" if sender == "user" else "w")

        color = "#3B82F6" if sender == "user" else "#10B981"

        bubble = tk.Label(
            outer,
            text=message,
            font=("Segoe UI", 12),
            bg=color,
            fg="white",
            padx=15,
            pady=10,
            wraplength=500,
            justify="left"
        )

        bubble.pack(anchor="e" if sender == "user" else "w")
        self.chat_canvas.update_idletasks()
        self.chat_canvas.yview_moveto(1.0)
        self.save_history(sender, message)

    def chatbot_response(self, text):
        text = text.lower().strip()

        if text in ["hello", "hi"]:
            responses = ["Hello there!", "Hi! Nice to meet you.", "Hey! How can I help?"]
            return random.choice(responses)

        elif text == "how are you":
            responses = ["I'm doing great!", "I'm fine, thanks!", "Doing awesome today!"]
            return random.choice(responses)

        elif text == "what is your name":
            return "I am Pro ChatBot."

        elif text == "good morning":
            return "Good morning! Have a productive day."

        elif text == "good evening":
            return "Good evening! Hope your day went well."

        elif text == "thank you":
            return "You're welcome."

        elif text == "who created you":
            return "I was created using Python and Tkinter."

        elif text == "help":
            return "Try saying hello, ask time/date, or chat with me."

        elif text == "time":
            return datetime.now().strftime("Current time: %H:%M:%S")

        elif text == "date":
            return datetime.now().strftime("Today's date: %d-%m-%Y")

        elif text == "bye":
            return "Goodbye! Have a great day."

        else:
            return "Sorry, I don't understand that."

    def typing_animation(self, user_text):
        self.add_message("bot", "Bot is typing...")
        self.root.after(1200, lambda: self.remove_typing_and_respond(user_text))

    def remove_typing_and_respond(self, user_text):
        if self.chat_frame.winfo_children():
            self.chat_frame.winfo_children()[-1].destroy()

        reply = self.chatbot_response(user_text)
        self.add_message("bot", reply)

    def send_message(self):
        text = self.entry.get().strip()

        if text == "":
            return

        self.add_message("user", text)
        self.entry.delete(0, tk.END)

        self.typing_animation(text)

    def clear_chat(self):
        for widget in self.chat_frame.winfo_children():
            widget.destroy()


root = tk.Tk()
app = ChatBotApp(root)
root.mainloop()