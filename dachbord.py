import tkinter as tk
from tkinter import ttk
from Notebook.products_view import create_products_notebook
from Notebook.suppliers_view import create_suppliers_notebook
from Notebook.customers_view import create_customers_notebook
from Notebook.stock_movements_view import create_stock_movements_notebook
from Notebook.parameters_view import create_parameters_notebook
import database.db as db

import sys
import os

if getattr(sys, 'frozen', False):
    base_path = sys._MEIPASS
else:
    base_path = os.path.dirname(__file__)

icon_path = os.path.join(base_path, 'icons', 'GScK.ico')


class Dachbord:
    def __init__(self):
        db.init_db()
        self.dachbord_window = tk.Tk()
        self.dachbord_window.geometry("1300x700")
        self.dachbord_window.title("ElectroStock")
        self.dachbord_window.minsize(600, 400)
        self.dachbord_window.iconbitmap(default=icon_path)

        self.hed_bar()
        self.body()

        self.dachbord_window.mainloop()

    def hed_bar(self):
        top_frame = tk.Frame(self.dachbord_window, bg="#2c3e50", height=80)
        top_frame.pack(fill=tk.X)
        top_frame.pack_propagate(False)
        
        user_info = tk.Label(
            top_frame,
            text="Bienvenue: Admin",
            bg="#2c3e50",
            fg="white",
            font=("Arial", 12, "bold")
        )
        user_info.pack(side=tk.LEFT, padx=20)
        
        # Date et heure
        self.time_label = tk.Label(
            top_frame,
            text=self.get_current_time(),
            bg="#2c3e50",
            fg="white",
            font=("Arial", 12)
        )
        self.time_label.pack(side=tk.RIGHT, padx=20)
        
        # Mettre à jour l'heure
        self.update_time()
    def get_current_time(self):
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    def update_time(self):
        self.time_label.config(text=self.get_current_time())
        self.dachbord_window.after(1000, self.update_time)



    def body(self):
        content_frame = tk.Frame(self.dachbord_window)
        content_frame.pack(side="top", fill="both", expand=True)

      
        # Barre latérale
        sidebar_frame = tk.Frame(content_frame, width=200, bg="#f8f9fa")
        sidebar_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        sidebar_frame.pack_propagate(False)
        self.create_sidebar(sidebar_frame)
        
        # Zone de contenu principale
        self.main_content = tk.Frame(content_frame)
        self.main_content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.create_all_notebooks()


    def create_sidebar(self, parent):
        # Boutons principaux
        buttons = [
            ("📦 Produits", self.show_products, "#3498db"),
            ("🏢 Fournisseurs", self.show_suppliers, "#2ecc71"),
            ("👤 Clients", self.show_customers, "#f1c40f"),
            ("📊 Stock", self.show_stock_movements, "#e74c3c"),
            ("⚙️ Paramètres", self.settings, "#9b59b6"),
        ]

        for text, command, color in buttons:
            btn = tk.Button(
                parent,
                text=text,
                command=command,
                bg=color,
                fg="white",
                font=("Arial", 12, "bold"),
                relief=tk.FLAT,
                padx=20,
                pady=10,
                width=15
            )
            btn.pack(pady=5, padx=10, fill=tk.X)
        

    def create_all_notebooks(self):
        """Créer tous les Notebooks"""
        self.notebook_product = ttk.Notebook(self.main_content)
        self.notebook_supplier = ttk.Notebook(self.main_content)
        self.notebook_customer = ttk.Notebook(self.main_content)
        self.notebook_stock = ttk.Notebook(self.main_content)
        self.notebook_parameter = ttk.Notebook(self.main_content)
        self.show_products()

    def clear_main_content(self):
        for widget in self.main_content.winfo_children():
            widget.destroy()
            
    def show_products(self):
        self.clear_main_content()
        notebook, tree, add_product = create_products_notebook(self.main_content, on_add=self.on_product_added)
        notebook.pack(fill=tk.BOTH, expand=True)

    def on_product_added(self, product):
        """Save product to DB and return new id"""
        # product may contain price_sale and optionally price_purchase
        return db.add_products(product['name'], product.get('price_sale', product.get('price', 0)), product['qty'], product.get('price_purchase', product.get('price', None)))

    # Contenu des onglets à ajouter ici
    def show_suppliers(self):
        self.clear_main_content()
        notebook, tree, add_supplier = create_suppliers_notebook(self.main_content)
        notebook.pack(fill=tk.BOTH, expand=True)
        
    def show_customers(self):
        self.clear_main_content()
        notebook, tree, add_customer = create_customers_notebook(self.main_content)
        notebook.pack(fill=tk.BOTH, expand=True)
    
    def show_stock_movements(self):
        
        self.clear_main_content()
        notebook, tree, add_movement = create_stock_movements_notebook(self.main_content)
        notebook.pack(fill=tk.BOTH, expand=True)
    def settings(self):
        self.clear_main_content()
        # نُعيد قيمتين فقط → notebook و invoice_tree
        notebook, invoice_tree = create_parameters_notebook(self.main_content)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        


if __name__ == "__main__":
    Dachbord()