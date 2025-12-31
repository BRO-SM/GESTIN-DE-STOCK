import tkinter as tk
from tkinter import ttk, messagebox
from controllers.product_controller import add_products, get_products, update_product, delete_product, search_products,  get_low_stock_products
from  controllers.stock_controller import get_inventory_summary


def create_products_notebook(parent, on_add=None):
    notebook = ttk.Notebook(parent)
    
    # إنشاء 3 تبويبات
    tab_stats = tk.Frame(notebook)      # Tab 1: الإحصائيات
    tab_list = tk.Frame(notebook)       # Tab 2: قائمة المنتجات
    tab_add = tk.Frame(notebook)        # Tab 3: إضافة منتج
    
    notebook.add(tab_stats, text="📊 Statistiques")
    notebook.add(tab_list, text="📋 Liste des Produits")
    notebook.add(tab_add, text="➕ Ajouter Produit")

    # ===== Tab 1: الإحصائيات والتحليلات =====
    stats_frame = tk.Frame(tab_stats, padx=20, pady=20)
    stats_frame.pack(fill="both", expand=True)
    
    # العنوان
    tk.Label(stats_frame, text="📈 STATISTIQUES DES PRODUITS", 
             font=("Arial", 16, "bold"), fg="#2c3e50").pack(pady=10)
    
    # إطار الكروت الإحصائية
    cards_frame = tk.Frame(stats_frame)
    cards_frame.pack(fill="x", pady=10)
    
    def create_stat_card(parent, title, value, color, icon="📊"):
        """إنشاء بطاقة إحصائية"""
        card = tk.Frame(parent, bg=color, relief=tk.RAISED, borderwidth=2, padx=15, pady=10)
        tk.Label(card, text=icon, bg=color, font=("Arial", 24)).pack(side="left", padx=(0, 10))
        
        info_frame = tk.Frame(card, bg=color)
        info_frame.pack(side="left")
        
        tk.Label(info_frame, text=title, bg=color, fg="white", 
                font=("Arial", 10)).pack(anchor="w")
        tk.Label(info_frame, text=str(value), bg=color, fg="white", 
                font=("Arial", 20, "bold")).pack(anchor="w")
        
        return card
    
    # الحصول على الإحصائيات
    try:
        summary = get_inventory_summary()
        low_stock = get_low_stock_products()
        
        # البطاقة 1: إجمالي المنتجات
        total_products = len(get_products())
        card1 = create_stat_card(cards_frame, "Produits Totaux", total_products, "#3498db", "📦")
        card1.pack(side="left", padx=5, fill="both", expand=True)
        
        # البطاقة 2: قيمة المخزون
        card2 = create_stat_card(cards_frame, "Valeur du Stock", 
                                f"{summary['inventory_value']:.2f} MAD", "#2ecc71", "💰")
        card2.pack(side="left", padx=5, fill="both", expand=True)
        
        # البطاقة 3: منتجات منخفضة المخزون
        card3 = create_stat_card(cards_frame, "Stock Faible", 
                                summary['low_stock_count'], "#e74c3c", "⚠️")
        card3.pack(side="left", padx=5, fill="both", expand=True)
        
    except Exception as e:
        print(f"Erreur chargement stats: {e}")
    
    # قسم المنتجات منخفضة المخزون
    tk.Label(stats_frame, text="📉 PRODUITS EN STOCK FAIBLE", 
             font=("Arial", 14, "bold"), fg="#c0392b").pack(pady=(20, 10))
    
    low_stock_frame = tk.Frame(stats_frame, bg="#f8f9fa", relief=tk.SUNKEN, borderwidth=1)
    low_stock_frame.pack(fill="both", expand=True, pady=10)
    
    # Treeview للمنتجات منخفضة المخزون (affiche prix vente, prix achat et seuil min)
    cols_low = ("id", "name", "price_sale", "price_purchase", "qty", "qty_min", "status")
    tree_low = ttk.Treeview(low_stock_frame, columns=cols_low, show="headings", height=8)
    
    for c, h in [("id","ID"), ("name","Nom"), ("price_sale","Prix Vente (MAD)"), ("price_purchase","Prix Achat (MAD)"), 
                 ("qty","Quantité"), ("qty_min","Seuil min"), ("status","Statut")]:
        tree_low.heading(c, text=h)
        tree_low.column(c, width=80 if c=="id" else 120, anchor="center")
    
    vsb_low = ttk.Scrollbar(low_stock_frame, orient="vertical", command=tree_low.yview)
    tree_low.configure(yscrollcommand=vsb_low.set)
    tree_low.pack(side="left", fill="both", expand=True)
    vsb_low.pack(side="right", fill="y")
    
    # تحميل المنتجات منخفضة المخزون
    def load_low_stock():
        for item in tree_low.get_children():
            tree_low.delete(item)
        
        try:
            low_products = get_low_stock_products()
            for prod in low_products:
                # prod: (id, name, price_sale, price_purchase, qty, qty_min)
                qty = prod[4]
                qty_min = prod[5]
                effective = qty_min if qty_min is not None else 5
                status = "CRITIQUE" if qty <= effective/2 else "FAIBLE"
                color = "#e74c3c" if qty <= effective/2 else "#f39c12"
                tree_low.insert("", "end", values=(prod[0], prod[1], f"{prod[2]:.2f}", f"{prod[3]:.2f}", qty, qty_min, status), 
                               tags=(status.lower(),))
            
            # تعيين الألوان
            tree_low.tag_configure("critique", background="#ffcccc")
            tree_low.tag_configure("faible", background="#fff3cd")
            
        except Exception as e:
            print(f"Erreur chargement stock faible: {e}")
    
    load_low_stock()
    
    # أزرار التحكم
    btn_frame_stats = tk.Frame(stats_frame)
    btn_frame_stats.pack(pady=10)
    
    tk.Button(btn_frame_stats, text="🔄 Actualiser", command=load_low_stock,
              bg="#3498db", fg="white", padx=15).pack(side="left", padx=5)
    
    tk.Button(btn_frame_stats, text="📋 Voir Tous les Produits", 
              command=lambda: notebook.select(1),  # الانتقال إلى Tab 2
              bg="#2ecc71", fg="white", padx=15).pack(side="left", padx=5)

    # ===== Tab 2: قائمة المنتجات (Treeview مع تحديث وحذف) =====
    list_frame = tk.Frame(tab_list)
    list_frame.pack(fill="both", expand=True, padx=10, pady=10)
    
    # شريط البحث
    search_frame = tk.Frame(list_frame)
    search_frame.pack(fill="x", pady=(0, 10))
    
    tk.Label(search_frame, text="Rechercher:").pack(side="left", padx=(0, 5))
    search_var = tk.StringVar()
    search_entry = tk.Entry(search_frame, textvariable=search_var, width=30)
    search_entry.pack(side="left", padx=5)
    
    def perform_search():
        keyword = search_var.get().strip()
        for item in tree.get_children():
            tree.delete(item)
        
        try:
            if keyword:
                results = search_products(keyword)
            else:
                results = get_products()
            
            for row in results:
                tree.insert("", "end", values=row)
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur de recherche: {e}")
    
    tk.Button(search_frame, text="🔍 Rechercher", command=perform_search,
              bg="#3498db", fg="white").pack(side="left", padx=5)
    
    tk.Button(search_frame, text="🔄 Actualiser Tout", 
              command=lambda: [search_var.set(""), perform_search()],
              bg="#95a5a6", fg="white").pack(side="left", padx=5)
    
    # Treeview لقائمة المنتجات (affiche prix vente, prix achat et seuil min)
    cols = ("id", "name", "price_sale", "price_purchase", "qty", "qty_min")
    tree = ttk.Treeview(list_frame, columns=cols, show="headings", height=15)
    
    for c, h in [("id","ID"), ("name","Nom"), ("price_sale","Prix Vente (MAD)"), ("price_purchase","Prix Achat (MAD)"), ("qty","Quantité"), ("qty_min","Seuil min")]:
        tree.heading(c, text=h)
        tree.column(c, width=80 if c=="id" else 150, anchor="center")
    
    vsb = ttk.Scrollbar(list_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)
    tree.pack(side="left", fill="both", expand=True)
    vsb.pack(side="right", fill="y")
    
    # تحميل المنتجات
    def load_products():
        for item in tree.get_children():
            tree.delete(item)
        try:
            for row in get_products():
                # row: (id, name, price_sale, price_purchase, qty, qty_min)
                tree.insert("", "end", values=(row[0], row[1], f"{row[2]:.2f}", f"{row[3]:.2f}", row[4], row[5]))
        except Exception as e:
            print("Error loading products:", e)
    
    load_products()
    
    # إطار أزرار التحكم
    control_frame = tk.Frame(list_frame)
    control_frame.pack(side="right", fill="y", padx=(10, 0))
    
    def edit_selected():
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Sélection", "Sélectionnez un produit à modifier")
            return
        
        item = tree.item(selection[0])
        values = item['values']
        
        # نافذة التعديل
        edit_window = tk.Toplevel(parent)
        edit_window.title(f"Modifier Produit: {values[1]}")
        edit_window.geometry("460x420")
        
        tk.Label(edit_window, text="Nom:", font=("Arial", 11)).pack(pady=(20, 5))
        name_var_edit = tk.StringVar(value=values[1])
        tk.Entry(edit_window, textvariable=name_var_edit, width=40).pack()
        
        tk.Label(edit_window, text="Prix Vente (MAD):", font=("Arial", 11)).pack(pady=(15, 5))
        price_sale_var_edit = tk.StringVar(value=str(values[2]))
        tk.Entry(edit_window, textvariable=price_sale_var_edit, width=40).pack()
        
        tk.Label(edit_window, text="Prix Achat (MAD):", font=("Arial", 11)).pack(pady=(15, 5))
        price_purchase_var_edit = tk.StringVar(value=str(values[3]))
        tk.Entry(edit_window, textvariable=price_purchase_var_edit, width=40).pack()
        
        tk.Label(edit_window, text="Quantité:", font=("Arial", 11)).pack(pady=(15, 5))
        qty_var_edit = tk.StringVar(value=str(values[4]))
        tk.Entry(edit_window, textvariable=qty_var_edit, width=40).pack()

        tk.Label(edit_window, text="Seuil Faible (qty_min):", font=("Arial", 11)).pack(pady=(15, 5))
        qty_min_var_edit = tk.StringVar(value=str(values[5]) if len(values) > 5 and values[5] is not None else "")
        tk.Entry(edit_window, textvariable=qty_min_var_edit, width=40).pack()
        
        def save_changes():
            try:
                qty_min_val = None
                qmin_s = qty_min_var_edit.get().strip()
                if qmin_s:
                    qty_min_val = int(qmin_s)

                update_product(
                    values[0],
                    name=name_var_edit.get().strip(),
                    price_sale=float(price_sale_var_edit.get()),
                    price_purchase=float(price_purchase_var_edit.get()),
                    qty=int(qty_var_edit.get()),
                    qty_min=qty_min_val
                )
                tree.item(selection[0], values=(
                    values[0],
                    name_var_edit.get().strip(),
                    float(price_sale_var_edit.get()),
                    float(price_purchase_var_edit.get()),
                    int(qty_var_edit.get()),
                    qty_min_val
                ))
                messagebox.showinfo("Succès", "Produit modifié avec succès")
                edit_window.destroy()
                load_low_stock()  # تحديث الإحصائيات
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur de modification: {e}")
        
        tk.Button(edit_window, text="💾 Enregistrer", command=save_changes,
                 bg="#27ae60", fg="white", padx=20, pady=5).pack(pady=20)
    
    def delete_selected():
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Sélection", "Sélectionnez un produit à supprimer")
            return
        
        item = tree.item(selection[0])
        values = item['values']
        
        if messagebox.askyesno("Confirmation", 
                              f"Voulez-vous vraiment supprimer le produit '{values[1]}'?"):
            try:
                delete_product(values[0])
                tree.delete(selection[0])
                messagebox.showinfo("Succès", "Produit supprimé avec succès")
                load_low_stock()  # تحديث الإحصائيات
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur de suppression: {e}")
    
    # أزرار التحكم في الجانب
    buttons = [
        ("✏️ Modifier", edit_selected, "#3498db"),
        ("🗑️ Supprimer", delete_selected, "#e74c3c"),
        ("🔄 Actualiser", load_products, "#2ecc71"),
        ("📊 Voir Stats", lambda: notebook.select(0), "#9b59b6"),
        ("➕ Nouveau", lambda: notebook.select(2), "#f1c40f")
    ]
    
    for text, command, color in buttons:
        btn = tk.Button(control_frame, text=text, command=command,
                       bg=color, fg="white", width=15, pady=8)
        btn.pack(pady=5)

    # ===== Tab 3: إضافة منتج جديد =====
    form = tk.Frame(tab_add, padx=30, pady=30)
    form.pack(expand=True)
    
    tk.Label(form, text="NOUVEAU PRODUIT", font=("Arial", 16, "bold"), 
             fg="#2c3e50").grid(row=0, column=0, columnspan=2, pady=(0, 20))
    
    # حقول الإدخال (rows shifted by +1 because header uses row=0)
    fields = [
        ("Nom du Produit:", 1),
        ("Prix Vente (MAD):", 2),
        ("Prix Achat (MAD):", 3),
        ("Quantité Initiale:", 4),
        ("Seuil Faible (qty_min):", 5)
    ]
    
    for label_text, row in fields:
        tk.Label(form, text=label_text, font=("Arial", 11)).grid(
            row=row, column=0, sticky="e", pady=10, padx=(0, 10))
    
    name_var = tk.StringVar()
    price_sale_var = tk.StringVar()
    price_purchase_var = tk.StringVar()
    qty_var = tk.StringVar(value="0")
    qty_min_var = tk.StringVar()
    
    tk.Entry(form, textvariable=name_var, font=("Arial", 11), width=30).grid(
        row=1, column=1, pady=10)
    tk.Entry(form, textvariable=price_sale_var, font=("Arial", 11), width=30).grid(
        row=2, column=1, pady=10)
    tk.Entry(form, textvariable=price_purchase_var, font=("Arial", 11), width=30).grid(
        row=3, column=1, pady=10)
    tk.Entry(form, textvariable=qty_var, font=("Arial", 11), width=30).grid(
        row=4, column=1, pady=10)
    tk.Entry(form, textvariable=qty_min_var, font=("Arial", 11), width=30).grid(
        row=5, column=1, pady=10)
    
    def add_to_tree(product, item_id=None):
        if item_id is None:
            new_id = len(tree.get_children()) + 1
        else:
            new_id = item_id
        # product: {name, price_sale, price_purchase, qty, qty_min}
        tree.insert("", "end", values=(new_id, product['name'], f"{product['price_sale']:.2f}", f"{product['price_purchase']:.2f}", product['qty'], product.get('qty_min')))
    
    def submit():
        name = name_var.get().strip()
        price_s = price_sale_var.get().strip()
        qty_s = qty_var.get().strip()
        
        if not name:
            messagebox.showwarning("Erreur", "Le nom du produit est requis")
            return
        
        try:
            price_sale = float(price_s) if price_s else 0.0
            if price_sale < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Erreur", "Prix de vente invalide (doit être un nombre positif)")
            return

        price_purchase = None
        try:
            price_purchase_s = price_purchase_var.get().strip()
            price_purchase = float(price_purchase_s) if price_purchase_s else None
            if price_purchase is not None and price_purchase < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Erreur", "Prix d'achat invalide (doit être un nombre positif)")
            return
        
        try:
            qty = int(qty_s) if qty_s else 0
            if qty < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Erreur", "Quantité invalide (doit être un nombre entier)")
            return

        # qty_min
        qty_min = None
        try:
            qty_min_s = qty_min_var.get().strip()
            qty_min = int(qty_min_s) if qty_min_s else None
            if qty_min is not None and qty_min < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Erreur", "Seuil faible invalide (doit être un entier >= 0)")
            return
        
        prod = {"name": name, "price_sale": price_sale, "price_purchase": price_purchase if price_purchase is not None else price_sale, "qty": qty, "qty_min": qty_min}
        
        try:
            # إضافة إلى قاعدة البيانات
            new_id = add_products(name, price_sale, qty, price_purchase, qty_min)
            
            # إضافة إلى Treeview
            add_to_tree(prod, item_id=new_id)
            
            # تحديث الإحصائيات
            load_low_stock()
            
            messagebox.showinfo("Succès", f"✅ Produit '{name}' ajouté avec succès!")
            
            # تفريغ الحقول
            name_var.set("")
            price_sale_var.set("")
            price_purchase_var.set("")
            qty_var.set("0")
            qty_min_var.set("")
            
            # الانتقال إلى قائمة المنتجات
            notebook.select(1)
            
        except Exception as e:
            messagebox.showerror("Erreur", f"❌ Échec d'ajout: {str(e)}")
    
    # إطار الأزرار
    btn_frame = tk.Frame(form)
    btn_frame.grid(row=4, column=0, columnspan=2, pady=30)
    
    tk.Button(btn_frame, text="💾 Enregistrer", command=submit,
             bg="#27ae60", fg="white", font=("Arial", 12, "bold"),
             padx=30, pady=10, cursor="hand2").pack(side="left", padx=10)
    
    tk.Button(btn_frame, text="🔄 Nouveau", 
             command=lambda: [name_var.set(""), price_sale_var.set(""), price_purchase_var.set(""), qty_var.set("0")],
             bg="#3498db", fg="white", font=("Arial", 12),
             padx=20, pady=10).pack(side="left", padx=10)
    
    tk.Button(btn_frame, text="📋 Voir Liste", 
             command=lambda: notebook.select(1),
             bg="#9b59b6", fg="white", font=("Arial", 12),
             padx=20, pady=10).pack(side="left", padx=10)
    
    notebook.pack(fill="both", expand=True)
    
    return notebook, tree, add_to_tree