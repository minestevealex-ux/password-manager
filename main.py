import customtkinter as ctk
from tkinter import messagebox
import json, os, hashlib, sys
from cryptography.fernet import Fernet
import random, string

# ------------------ PATH ------------------ #
def get_base_path():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

BASE_DIR = get_base_path()

KEY_FILE = os.path.join(BASE_DIR, "key.key")
DATA_FILE = os.path.join(BASE_DIR, "passwords.json")
MASTER_FILE = os.path.join(BASE_DIR, "master.hash")

# ------------------ UI ------------------ #
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ------------------ HELPERS ------------------ #
def load_key():
    if not os.path.exists(KEY_FILE):
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
    return open(KEY_FILE, "rb").read()

def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    return json.load(open(DATA_FILE))

def save_data(data):
    json.dump(data, open(DATA_FILE, "w"), indent=4)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ------------------ LOGIN ------------------ #
def verify_master_password(root):
    login = ctk.CTkToplevel(root)
    login.title("Login")
    login.geometry("320x180")

    ctk.CTkLabel(login, text="Master Password", font=("Arial", 16)).pack(pady=15)
    entry = ctk.CTkEntry(login, show="*")
    entry.pack(pady=10)

    def check():
        pwd = entry.get()

        if not os.path.exists(MASTER_FILE):
            open(MASTER_FILE, "w").write(hash_password(pwd))
            messagebox.showinfo("Setup", "Password set")
            login.destroy()
        else:
            stored = open(MASTER_FILE).read()
            if hash_password(pwd) == stored:
                login.destroy()
            else:
                messagebox.showerror("Error", "Wrong password")

    ctk.CTkButton(login, text="Unlock", command=check).pack(pady=10)
    root.wait_window(login)

# ------------------ APP ------------------ #
class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Password Manager")
        self.root.geometry("500x420")

        self.fernet = Fernet(load_key())

        self.build_ui()

    def build_ui(self):
        # ---------- TITLE ----------
        title = ctk.CTkLabel(self.root, text="🔐 Password Manager", font=("Arial", 22))
        title.pack(pady=15)

        # ---------- INPUT FRAME ----------
        input_frame = ctk.CTkFrame(self.root)
        input_frame.pack(padx=20, pady=10, fill="x")

        self.service_entry = ctk.CTkEntry(input_frame, placeholder_text="Service (e.g. Gmail)")
        self.service_entry.pack(padx=10, pady=10, fill="x")

        self.password_entry = ctk.CTkEntry(input_frame, placeholder_text="Password", show="*")
        self.password_entry.pack(padx=10, pady=10, fill="x")

        # ---------- ACTION FRAME ----------
        action_frame = ctk.CTkFrame(self.root)
        action_frame.pack(padx=20, pady=10, fill="x")

        ctk.CTkButton(action_frame, text="Add", command=self.add).grid(row=0, column=0, padx=10, pady=10)
        ctk.CTkButton(action_frame, text="Get", command=self.get).grid(row=0, column=1, padx=10)
        ctk.CTkButton(action_frame, text="Delete", command=self.delete).grid(row=0, column=2, padx=10)

        ctk.CTkButton(action_frame, text="Generate", command=self.generate).grid(row=1, column=0, padx=10, pady=10)
        ctk.CTkButton(action_frame, text="Copy", command=self.copy).grid(row=1, column=1, padx=10)
        ctk.CTkButton(action_frame, text="List", command=self.list_services).grid(row=1, column=2, padx=10)

    # ---------- FUNCTIONS ----------
    def add(self):
        s, p = self.service_entry.get(), self.password_entry.get()
        if not s or not p:
            messagebox.showerror("Error", "Fill all fields")
            return

        data = load_data()
        data[s] = self.fernet.encrypt(p.encode()).decode()
        save_data(data)

        messagebox.showinfo("Saved", "Password added")

    def get(self):
        s = self.service_entry.get()
        data = load_data()

        if s not in data:
            messagebox.showerror("Error", "Not found")
            return

        p = self.fernet.decrypt(data[s].encode()).decode()
        self.password_entry.delete(0, "end")
        self.password_entry.insert(0, p)

    def delete(self):
        s = self.service_entry.get()
        data = load_data()

        if s in data:
            del data[s]
            save_data(data)
            messagebox.showinfo("Deleted", "Removed")
        else:
            messagebox.showerror("Error", "Not found")

    def generate(self):
        chars = string.ascii_letters + string.digits
        p = ''.join(random.choice(chars) for _ in range(12))
        self.password_entry.delete(0, "end")
        self.password_entry.insert(0, p)

    def copy(self):
        p = self.password_entry.get()
        self.root.clipboard_clear()
        self.root.clipboard_append(p)
        messagebox.showinfo("Copied", "Password copied")

    def list_services(self):
        data = load_data()
        msg = "\n".join(data.keys()) if data else "No saved services"
        messagebox.showinfo("Services", msg)

# ------------------ RUN ------------------ #
root = ctk.CTk()
root.withdraw()

verify_master_password(root)

root.deiconify()
App(root)

root.mainloop()