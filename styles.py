import tkinter as tk
from tkinter import ttk, scrolledtext

class Styles:
    @staticmethod
    def apply_styles():
        style = ttk.Style()
        style.configure('TFrame', background='#39393D')
        style.configure('TLabel', background='#39393D', font=('Arial', 12, 'bold'), foreground='white', justify=tk.CENTER)
        style.configure('TButton', background='#39393D', font=('Arial', 10))
        style.configure('TScrolledText', font=('Arial', 10))