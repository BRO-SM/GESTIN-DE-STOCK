import tkinter as tk
from tkinter import ttk, messagebox
from controllers.stock_controller import add_stock_movement, get_stock_movements, get_inventory_summary
from controllers.product_controller import get_products,  get_low_stock_products
from controllers.supplier_controller import get_suppliers
from controllers.customer_controller import get_customers
from datetime import datetime, timedelta

def create_stock_movements_notebook(parent, on_add=None):
    notebook = ttk.Notebook(parent)
    
    # إنشاء 3 تبويبات
    tab_stats = tk.Frame(notebook)      # Tab 1: الإحصائيات والتحليلات
    tab_list = tk.Frame(notebook)       # Tab 2: قائمة الحركات
    tab_add = tk.Frame(notebook)        # Tab 3: إضافة حركة
    
    notebook.add(tab_stats, text="📊 Statistiques Stock")
    notebook.add(tab_list, text="📋 Liste des Mouvements")
    notebook.add(tab_add, text="➕ Nouveau Mouvement")

    # ===== Tab 1: الإحصائيات والتحليلات =====
    stats_frame = tk.Frame(tab_stats, padx=20, pady=20, bg="#f8f9fa")
    stats_frame.pack(fill="both", expand=True)
    
    # العنوان
    title_frame = tk.Frame(stats_frame, bg="#e74c3c", height=70)
    title_frame.pack(fill="x", pady=(0, 25))
    title_frame.pack_propagate(False)
    
    tk.Label(title_frame, text="📈 ANALYSE DU STOCK", 
             font=("Arial", 18, "bold"), fg="white", bg="#e74c3c").pack(pady=20)
    
    # إطار الكروت الإحصائية
    cards_frame = tk.Frame(stats_frame)
    cards_frame.pack(fill="x", pady=10)
    
    def create_stat_card(parent, title, value, color, icon="📊"):
        """إنشاء بطاقة إحصائية"""
        card = tk.Frame(parent, bg=color, relief=tk.RAISED, borderwidth=2, 
                       padx=25, pady=20, highlightbackground="#f1948a", 
                       highlightthickness=1)
        
        # الأيقونة
        icon_frame = tk.Frame(card, bg=color)
        icon_frame.pack(side="left", padx=(0, 20))
        tk.Label(icon_frame, text=icon, bg=color, font=("Arial", 32), 
                fg="white").pack()
        
        # المعلومات
        info_frame = tk.Frame(card, bg=color)
        info_frame.pack(side="left")
        
        tk.Label(info_frame, text=title, bg=color, fg="white", 
                font=("Arial", 12)).pack(anchor="w")
        tk.Label(info_frame, text=str(value), bg=color, fg="white", 
                font=("Arial", 24, "bold")).pack(anchor="w")
        
        return card
    
    # تحميل الإحصائيات
    def load_stats():
        try:
            summary = get_inventory_summary()
            low_stock = get_low_stock_products()
            
            # تحديث البطاقات
            for widget in cards_frame.winfo_children():
                widget.destroy()
            
            # البطاقة 1: إجمالي الحركات
            card1 = create_stat_card(cards_frame, "Mouvements Totaux", 
                                    summary['total_movements'], "#e74c3c", "📊")
            card1.pack(side="left", padx=12, fill="both", expand=True)
            
            # البطاقة 2: إجمالي المشتريات
            card2 = create_stat_card(cards_frame, "Achats Totaux", 
                                    f"{summary['total_purchases']} unités", "#3498db", "🛒")
            card2.pack(side="left", padx=12, fill="both", expand=True)
            
            # البطاقة 3: إجمالي المبيعات
            card3 = create_stat_card(cards_frame, "Ventes Totales", 
                                    f"{summary['total_sales']} unités", "#2ecc71", "💰")
            card3.pack(side="left", padx=12, fill="both", expand=True)
            
        except Exception as e:
            print(f"Erreur chargement stats stock: {e}")
    
    load_stats()
    
    # إطار للأرقام المالية
    finance_frame = tk.Frame(stats_frame, bg="white", relief=tk.SUNKEN, 
                            borderwidth=1, padx=20, pady=20)
    finance_frame.pack(fill="x", pady=20)
    
    # Header (use grid to avoid mixing pack/grid in this frame)
    tk.Label(finance_frame, text="💰 ANALYSE FINANCIÈRE", 
             font=("Arial", 14, "bold"), fg="#2c3e50", bg="white").grid(row=0, column=0, columnspan=2, pady=(0, 10), sticky="w")
    
    def create_finance_row(parent, title, value, row, color="#2c3e50"):
        tk.Label(parent, text=title, font=("Arial", 11), 
                bg="white").grid(row=row, column=0, sticky="w", pady=6)
        tk.Label(parent, text=value, font=("Arial", 11, "bold"), 
                fg=color, bg="white").grid(row=row, column=1, sticky="e", pady=6)
    
    try:
        summary = get_inventory_summary()
        create_finance_row(finance_frame, "Valeur totale des achats:", 
                          f"{summary['total_purchase_value']:,.2f} MAD", 1, "#e74c3c")
        create_finance_row(finance_frame, "Valeur totale des ventes:", 
                          f"{summary['total_sales_value']:,.2f} MAD", 2, "#27ae60")
        create_finance_row(finance_frame, "Valeur totale du stock:", 
                          f"{summary['inventory_value']:,.2f} MAD", 3, "#3498db")
        
        # حساب الربح الإجمالي
        profit = summary['total_sales_value'] - summary['total_purchase_value']
        profit_color = "#27ae60" if profit >= 0 else "#e74c3c"
        create_finance_row(finance_frame, "Profit estimé:", 
                          f"{profit:,.2f} MAD", 4, profit_color)
        
    except Exception as e:
        print(f"Erreur calcul financier: {e}")
    
    # قسم المنتجات منخفضة المخزون
    tk.Label(stats_frame, text="⚠️ PRODUITS EN STOCK FAIBLE", 
             font=("Arial", 14, "bold"), fg="#c0392b", bg="#f8f9fa").pack(pady=(20, 10))
    
    low_stock_frame = tk.Frame(stats_frame, bg="white", relief=tk.SUNKEN, 
                              borderwidth=1, padx=15, pady=15)
    low_stock_frame.pack(fill="both", expand=True, pady=10)
    
    # Treeview للمنتجات منخفضة المخزون (affiche prix vente et prix achat et seuil min)
    cols_low = ("id", "name", "price_sale", "price_purchase", "qty", "qty_min", "status")
    tree_low = ttk.Treeview(low_stock_frame, columns=cols_low, show="headings", height=6)
    
    for c, h in [("id","ID"), ("name","Produit"), ("price_sale","Prix Vente"), ("price_purchase","Prix Achat"), 
                 ("qty","Quantité"), ("qty_min","Seuil min"), ("status","Statut")]:
        tree_low.heading(c, text=h)
        tree_low.column(c, width=70 if c=="id" else 130, anchor="center")
    
    vsb_low = ttk.Scrollbar(low_stock_frame, orient="vertical", command=tree_low.yview)
    tree_low.configure(yscrollcommand=vsb_low.set)
    tree_low.pack(side="left", fill="both", expand=True)
    vsb_low.pack(side="right", fill="y")
    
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
                color_tag = "critique" if qty <= effective/2 else "faible"
                tree_low.insert("", "end", values=(prod[0], prod[1], f"{prod[2]:.2f}", f"{prod[3]:.2f}", qty, qty_min, status), 
                               tags=(color_tag,))
            
            # تعيين الألوان
            tree_low.tag_configure("critique", background="#ffcccc")
            tree_low.tag_configure("faible", background="#fff3cd")
            
        except Exception as e:
            print(f"Erreur chargement stock faible: {e}")
    
    load_low_stock()
    
    # أزرار التحكم
    btn_frame_stats = tk.Frame(stats_frame, bg="#f8f9fa")
    btn_frame_stats.pack(pady=20)
    
    tk.Button(btn_frame_stats, text="🔄 Actualiser Stats", 
              command=lambda: [load_stats(), load_low_stock()],
              bg="#e74c3c", fg="white", font=("Arial", 10, "bold"),
              padx=20, pady=10).pack(side="left", padx=8)
    
    tk.Button(btn_frame_stats, text="📋 Voir Tous les Mouvements", 
              command=lambda: notebook.select(1),
              bg="#3498db", fg="white", font=("Arial", 10, "bold"),
              padx=20, pady=10).pack(side="left", padx=8)

    # ===== Tab 2: قائمة الحركات مع البحث والتصفية =====
    list_frame = tk.Frame(tab_list, padx=20, pady=20)
    list_frame.pack(fill="both", expand=True)
    
    # شريط البحث والتصفية
    filter_frame = tk.Frame(list_frame)
    filter_frame.pack(fill="x", pady=(0, 15))
    
    # تصفية بنوع الحركة
    tk.Label(filter_frame, text="Filtrer par:", font=("Arial", 11)).pack(side="left", padx=(0, 10))
    
    filter_type_var = tk.StringVar(value="Tous")
    filter_type_cb = ttk.Combobox(filter_frame, textvariable=filter_type_var, 
                                 values=["Tous", "Achat", "Vente"], 
                                 state="readonly", width=12)
    filter_type_cb.pack(side="left", padx=5)
    
    # تصفية بالتاريخ
    tk.Label(filter_frame, text="Date du:", font=("Arial", 11)).pack(side="left", padx=(20, 5))
    date_from_var = tk.StringVar()
    tk.Entry(filter_frame, textvariable=date_from_var, width=12).pack(side="left", padx=5)
    
    tk.Label(filter_frame, text="au:", font=("Arial", 11)).pack(side="left", padx=(10, 5))
    date_to_var = tk.StringVar()
    tk.Entry(filter_frame, textvariable=date_to_var, width=12).pack(side="left", padx=5)
    
    # زر التصفية
    tk.Button(filter_frame, text="🔍 Appliquer Filtres", 
              command=lambda: apply_filters(),
              bg="#3498db", fg="white").pack(side="left", padx=20)
    
    tk.Button(filter_frame, text="🗑️ Réinitialiser", 
              command=lambda: reset_filters(),
              bg="#95a5a6", fg="white").pack(side="left", padx=5)
    
    # Treeview لقائمة الحركات
    cols = ("id", "produit", "quantite", "type", "prix", "date", "partenaire")
    tree = ttk.Treeview(list_frame, columns=cols, show="headings", height=18)
    
    for c, h in [("id","ID"), ("produit","Produit"), ("quantite","Quantité"), 
                 ("type","Type"), ("prix","Prix (MAD)"), ("date","Date"), 
                 ("partenaire","Partenaire")]:
        tree.heading(c, text=h)
        tree.column(c, width=70 if c=="id" else 130, anchor="center")
    
    # إضافة Scrollbar
    vsb = ttk.Scrollbar(list_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)
    
    # إطار جانبي للأزرار
    sidebar = tk.Frame(list_frame, bg="#ecf0f1", relief=tk.RAISED, borderwidth=1)
    sidebar.pack(side="right", fill="y", padx=(15, 0))
    
    tree.pack(side="left", fill="both", expand=True)
    vsb.pack(side="left", fill="y")
    
    # تحميل الحركات
    def load_movements():
        for item in tree.get_children():
            tree.delete(item)
        try:
            movements = get_stock_movements()
            for mvt in movements:
                id_mvt, produit, quantite, type_mvt, prix, date, partenaire, _ = mvt
                signe = "+" if type_mvt == "Achat" else "-"
                tree.insert("", "end", values=(
                    id_mvt,
                    produit,
                    f"{signe}{abs(quantite)}",
                    type_mvt,
                    f"{prix:.2f}",
                    date[:10] if date else "N/A",
                    partenaire if partenaire else "Non spécifié"
                ))
        except Exception as e:
            print("Error loading movements:", e)
    
    load_movements()
    
    # وظائف التصفية
    def apply_filters():
        # هنا يمكن إضافة منطق التصفية المتقدم
        load_movements()
    
    def reset_filters():
        filter_type_var.set("Tous")
        date_from_var.set("")
        date_to_var.set("")
        load_movements()
    
    # أزرار التحكم في الشريط الجانبي
    control_buttons = [
        ("🗑️ Supprimer", None, "#e74c3c"),
        ("🔄 Actualiser", load_movements, "#2ecc71"),
        ("📊 Voir Stats", lambda: notebook.select(0), "#9b59b6"),
        ("➕ Nouveau", lambda: notebook.select(2), "#f1c40f")
    ]
    
    for text, command, color in control_buttons:
        btn = tk.Button(sidebar, text=text, command=command if command else lambda: None,
                       bg=color, fg="white", font=("Arial", 11),
                       width=15, pady=10, relief=tk.RAISED)
        btn.pack(pady=8, padx=5)

    # ===== Tab 3: إضافة حركة جديدة =====
    add_frame = tk.Frame(tab_add, padx=40, pady=40, bg="#f9f0f0")
    add_frame.pack(fill="both", expand=True)
    
    # العنوان
    header_frame = tk.Frame(add_frame, bg="#e74c3c", height=80)
    header_frame.pack(fill="x", pady=(0, 30))
    header_frame.pack_propagate(False)
    
    tk.Label(header_frame, text="➕ NOUVEAU MOUVEMENT DE STOCK", 
             font=("Arial", 18, "bold"), fg="white", bg="#e74c3c").pack(pady=25)
    
    # إطار النموذج
    form_frame = tk.Frame(add_frame, bg="white", relief=tk.RAISED, 
                         borderwidth=2, padx=40, pady=30)
    form_frame.pack()
    
    # Sub-title (use grid so all children of form_frame use grid)
    tk.Label(form_frame, text="Sélectionnez le produit et spécifiez les détails:", 
             font=("Arial", 12, "bold"), fg="#2c3e50", bg="white").grid(row=0, column=0, columnspan=3, pady=(0, 15), sticky="w")
    
    # حقول الإدخال (نستخدم صفوف نسبية بعد العنوان)
    fields = [
        "Produit *:",
        "Quantité *:",
        "Prix unitaire (MAD):",
        "Type de mouvement *:",
        "Partenaire:"
    ]
    
    var_produit = tk.StringVar()
    var_quantite = tk.StringVar()
    var_prix = tk.StringVar()
    var_type = tk.StringVar(value="Achat")
    var_partenaire = tk.StringVar()
    
    entry_vars = [var_produit, var_quantite, var_prix, var_type, var_partenaire]
    
    # بيانات التحميل
    valeurs_produits = []
    map_produits = {}
    map_stock = {}
    map_price_sale = {}
    map_price_purchase = {}
    
    try:
        for pid, nom, price_sale, price_purchase, qte, qty_min in get_products():
            valeurs_produits.append(nom)
            map_produits[nom] = pid
            map_stock[nom] = qte
            map_price_sale[nom] = price_sale
            map_price_purchase[nom] = price_purchase
    except Exception as e:
        print(f"Erreur chargement produits: {e}")
    
    # بيانات الشركاء
    map_fournisseurs = {}
    map_clients = {}
    
    try:
        for sid, nom, email, tel in get_suppliers():
            map_fournisseurs[nom] = sid
    except Exception:
        pass
    
    try:
        for cid, nom, email, tel in get_customers():
            map_clients[nom] = cid
    except Exception:
        pass
    
    # تسمية الشريك الديناميكية
    partner_label = tk.Label(form_frame, text="Fournisseur:", bg="white")
    
    for i, label_text in enumerate(fields):
        row = i + 1
        tk.Label(form_frame, text=label_text, font=("Arial", 11), 
                bg="white", fg="#2c3e50").grid(row=row, column=0, 
                sticky="e", pady=10, padx=(0, 15))
        
        if i == 0:  # منتج
            cb = ttk.Combobox(form_frame, textvariable=var_produit, 
                             values=valeurs_produits, state="readonly", 
                             width=35, font=("Arial", 11))
            cb.grid(row=row, column=1, pady=10)
            
            def update_stock_display(*args):
                produit = var_produit.get()
                if produit in map_stock:
                    stock_label.config(text=f"Stock disponible: {map_stock[produit]} unités")
                    # Définir le prix par défaut selon le type de mouvement
                    try:
                        if var_type.get() == "Achat":
                            prix_default = map_price_purchase.get(produit)
                        else:
                            prix_default = map_price_sale.get(produit)
                        if prix_default is not None:
                            var_prix.set(f"{prix_default:.2f}")
                        else:
                            var_prix.set("")
                    except Exception:
                        var_prix.set("")
                else:
                    stock_label.config(text="Stock disponible: 0 unité")
                    var_prix.set("")
            
            var_produit.trace('w', update_stock_display)

            
            # تسمية عرض المخزون
            stock_label = tk.Label(form_frame, text="Stock disponible: 0 unité", 
                                  font=("Arial", 10, "italic"), fg="#3498db", bg="white")
            stock_label.grid(row=row, column=2, sticky="w", padx=(10, 0), pady=10)
            
        elif i == 1:  # كمية
            tk.Entry(form_frame, textvariable=var_quantite, font=("Arial", 11), 
                    width=35, bg="#f8f9fa", relief=tk.SUNKEN, 
                    borderwidth=1).grid(row=row, column=1, pady=10)
            
        elif i == 2:  # سعر
            tk.Entry(form_frame, textvariable=var_prix, font=("Arial", 11), 
                    width=35, bg="#f8f9fa", relief=tk.SUNKEN, 
                    borderwidth=1).grid(row=row, column=1, pady=10)
            
        elif i == 3:  # نوع الحركة
            cb = ttk.Combobox(form_frame, textvariable=var_type, 
                             values=["Achat", "Vente"], state="readonly", 
                             width=35, font=("Arial", 11))
            cb.grid(row=row, column=1, pady=10)
            
            def update_partner_list(*args):
                type_mvt = var_type.get()
                if type_mvt == "Achat":
                    partner_label.config(text="Fournisseur:")
                    cb_partenaire['values'] = list(map_fournisseurs.keys())
                else:
                    partner_label.config(text="Client:")
                    cb_partenaire['values'] = list(map_clients.keys())
                # Définir le prix par défaut selon le type et le produit sélectionné
                produit = var_produit.get()
                if produit:
                    if type_mvt == "Achat":
                        prix_default = map_price_purchase.get(produit)
                    else:
                        prix_default = map_price_sale.get(produit)
                    if prix_default is not None:
                        var_prix.set(f"{prix_default:.2f}")
                    else:
                        var_prix.set("")
                var_partenaire.set("")
            
            var_type.trace('w', update_partner_list)
            
        elif i == 4:  # شريك
            partner_label.grid(row=row, column=0, sticky="e", pady=10, padx=(0, 15))
            cb_partenaire = ttk.Combobox(form_frame, textvariable=var_partenaire, 
                                        state="readonly", width=35, font=("Arial", 11))
            cb_partenaire.grid(row=row, column=1, pady=10)
            
            # التهيئة الأولية
            update_partner_list()
    
    def soumettre_mouvement():
        """Soumettre un nouveau mouvement de stock"""
        # التحقق من البيانات
        if not var_produit.get().strip():
            messagebox.showwarning("Erreur", "❌ Veuillez sélectionner un produit")
            return
        
        if not var_quantite.get().strip():
            messagebox.showwarning("Erreur", "❌ Veuillez saisir une quantité")
            return
        
        try:
            quantite = int(var_quantite.get().strip())
            if quantite <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Erreur", "❌ Quantité invalide (doit être un nombre positif)")
            return
        
        try:
            prix = float(var_prix.get().strip()) if var_prix.get().strip() else 0.0
            if prix < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Erreur", "❌ Prix invalide (doit être un nombre positif)")
            return
        
        # التحقق من المخزون للبيع
        if var_type.get() == "Vente":
            stock_actuel = map_stock.get(var_produit.get(), 0)
            if quantite > stock_actuel:
                messagebox.showwarning("Erreur", 
                    f"❌ Stock insuffisant!\n"
                    f"   Disponible: {stock_actuel} unités\n"
                    f"   Demandé: {quantite} unités")
                return
        
        # الحصول على معرفات
        id_produit = map_produits.get(var_produit.get())
        if not id_produit:
            messagebox.showwarning("Erreur", "❌ Produit introuvable")
            return
        
        # الحصول على معرف الشريك
        nom_partenaire = var_partenaire.get().strip()
        if var_type.get() == "Achat":
            id_partenaire = map_fournisseurs.get(nom_partenaire)
            type_partenaire = "supplier"
        else:
            id_partenaire = map_clients.get(nom_partenaire)
            type_partenaire = "customer"
        
        # ضبط الكمية (سالبة للبيع)
        quantite_finale = -quantite if var_type.get() == "Vente" else quantite
        
        try:
            # إضافة إلى قاعدة البيانات
            nouvel_id = add_stock_movement(
                id_produit, 
                quantite_finale, 
                prix, 
                id_partenaire, 
                var_type.get(), 
                type_partenaire
            )
            
            # تحديث المخزون المحلي
            if var_type.get() == "Achat":
                map_stock[var_produit.get()] = map_stock.get(var_produit.get(), 0) + quantite
            else:
                map_stock[var_produit.get()] = map_stock.get(var_produit.get(), 0) - quantite
            
            # رسالة النجاح
            messagebox.showinfo("Succès", 
                f"✅ Mouvement de {var_type.get()} ajouté avec succès!\n"
                f"   Produit: {var_produit.get()}\n"
                f"   Quantité: {quantite} unités\n"
                f"   Prix: {prix:.2f} MAD\n"
                f"   Nouveau stock: {map_stock.get(var_produit.get(), 0)} unités")
            
            # تفريغ الحقول
            var_produit.set("")
            var_quantite.set("")
            var_prix.set("")
            var_partenaire.set("")
            
            # تحديث العروض
            stock_label.config(text="Stock disponible: 0 unité")
            load_movements()
            load_stats()
            load_low_stock()
            
            # الانتقال إلى قائمة الحركات
            notebook.select(1)
            
        except Exception as e:
            messagebox.showerror("Erreur", f"❌ Échec d'ajout: {str(e)}")
    
    # أزرار التحكم
    button_frame = tk.Frame(form_frame, bg="white")
    # ضع الأزرار في صف بعد الحقول (ديناميكي)
    button_frame.grid(row=len(fields)+1, column=0, columnspan=3, pady=20)
    
    tk.Button(button_frame, text="💾 Enregistrer le Mouvement", 
              command=soumettre_mouvement,
              bg="#27ae60", fg="white", font=("Arial", 13, "bold"),
              padx=30, pady=14, cursor="hand2").pack(side="left", padx=15)
    
    tk.Button(button_frame, text="🔄 Nouveau Formulaire", 
              command=lambda: [v.set("") for v in entry_vars[:3]] + 
                            [var_partenaire.set(""), 
                             stock_label.config(text="Stock disponible: 0 unité")],
              bg="#3498db", fg="white", font=("Arial", 13),
              padx=25, pady=14).pack(side="left", padx=15)
    
    tk.Button(button_frame, text="📋 Voir Mouvements", 
              command=lambda: notebook.select(1),
              bg="#9b59b6", fg="white", font=("Arial", 13),
              padx=25, pady=14).pack(side="left", padx=15)
    
    notebook.pack(fill="both", expand=True)
    
    return notebook, tree, soumettre_mouvement