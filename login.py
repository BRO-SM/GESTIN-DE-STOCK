import tkinter as tk
import sqlite3
from tkinter import messagebox
import os
import sys

if getattr(sys, 'frozen', False):
    # EXE mode (PyInstaller)
    base_path = sys._MEIPASS
else:
    # Normal Python
    base_path = os.path.dirname(__file__)

DB_PATH = os.path.join(base_path, 'database', 'data.db')

class Login:
    def __init__(self, on_success=None):
        """Compact, centered login view. Pass on_success callback to be called with user info on successful login."""
        self.on_success = on_success

        # Window setup
        self.login_window = tk.Tk()
        width, height = 360, 220
        self.login_window.title("Connexion")
        self.login_window.resizable(False, False)

        # Center the window on screen
        sw = self.login_window.winfo_screenwidth()
        sh = self.login_window.winfo_screenheight()
        x = (sw - width) // 2
        y = (sh - height) // 2
        self.login_window.geometry(f"{width}x{height}+{x}+{y}")

        # Main card frame
        card = tk.Frame(self.login_window, bg="#ffffff", relief=tk.RIDGE, bd=1)
        card.place(relx=0.5, rely=0.5, anchor="c")

        # Title
        tk.Label(card, text="🔒 Connexion", font=("Arial", 14, "bold"), bg="#ffffff").grid(row=0, column=0, columnspan=3, pady=(8, 12))

        # Username
        tk.Label(card, text="Nom d'utilisateur", bg="#ffffff").grid(row=1, column=0, sticky="e", padx=(8, 6))
        self.username_entry = tk.Entry(card, width=28)
        self.username_entry.grid(row=1, column=1, columnspan=2, pady=4, padx=(0, 8))

        # Password
        tk.Label(card, text="Mot de passe", bg="#ffffff").grid(row=2, column=0, sticky="e", padx=(8, 6))
        self.password_entry = tk.Entry(card, show="*", width=28)
        self.password_entry.grid(row=2, column=1, columnspan=2, pady=4, padx=(0, 8))

        # Show password checkbox
        self.show_pw_var = tk.BooleanVar(value=False)
        tk.Checkbutton(card, text="Afficher", variable=self.show_pw_var, bg="#ffffff",
                       command=self._toggle_password_display).grid(row=3, column=1, sticky="w", padx=(0, 8))

        # Info / error label
        self.info_label = tk.Label(card, text="", fg="#c0392b", bg="#ffffff", font=("Arial", 9))
        self.info_label.grid(row=4, column=0, columnspan=3, pady=(4, 8))


        # Buttons: Login and Demo
        btn_login = tk.Button(card, text="Se connecter", bg="#27ae60", fg="white", width=12,
                              command=self.login)
        btn_login.grid(row=5, column=0, pady=(2, 8), padx=6)

        btn_quit = tk.Button(card, text="Quitter", bg="#e74c3c", fg="white", width=10,
                             command=self.login_window.destroy)
        btn_quit.grid(row=5, column=1, pady=(2, 8), padx=6)


        tk.Label(card, text="la nom ='admin' =>   le mot de passe = 'admin1'", bg="#ffffff", font=("Arial", 8)).grid(row=6, column=0, columnspan=3, pady=(0, 8))

        # Bind Enter key
        self.login_window.bind('<Return>', lambda event: self.login())



        # Autofocus
        self.username_entry.focus_set()

        self.login_window.mainloop()

    def _toggle_password_display(self):
        if self.show_pw_var.get():
            self.password_entry.config(show='')
        else:
            self.password_entry.config(show='*')


    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            self.info_label.config(text="Veuillez remplir tous les champs")
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            cursor.execute("SELECT id, username FROM users WHERE username=? AND password=?", (username, password))
            user = cursor.fetchone()

            conn.close()

            if user:
                self.info_label.config(text="", fg="#27ae60")
                try:
                    self.login_window.destroy()
                except Exception:
                    pass

                try:
                    if self.on_success:
                        self.on_success({'id': user[0], 'username': user[1]})
                except Exception as e:
                    print(f"Error in on_success callback: {e}")
            else:
                self.info_label.config(text="Nom d'utilisateur ou mot de passe incorrect")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la connexion: {e}")

            print(f"Error in login: {e}")


if __name__ == "__main__":
    Login()

  
