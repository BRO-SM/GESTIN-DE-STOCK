import tkinter as tk
from tkinter import ttk, messagebox
from controllers.customer_controller import add_customer, get_customers, update_customer, delete_customer, search_customers

def create_customers_notebook(parent, on_add=None):
    notebook = ttk.Notebook(parent)
    
    # إنشاء 3 تبويبات
    tab_stats = tk.Frame(notebook)      # Tab 1: الإحصائيات
    tab_list = tk.Frame(notebook)       # Tab 2: قائمة العملاء
    tab_add = tk.Frame(notebook)        # Tab 3: إضافة عميل
    
    notebook.add(tab_stats, text="📊 Statistiques Clients")
    notebook.add(tab_list, text="📋 Liste des Clients")
    notebook.add(tab_add, text="➕ Ajouter Client")

    # ===== Tab 1: الإحصائيات والتحليلات =====
    stats_frame = tk.Frame(tab_stats, padx=20, pady=20, bg="#f8f9fa")
    stats_frame.pack(fill="both", expand=True)
    
    # العنوان
    title_frame = tk.Frame(stats_frame, bg="#34495e", height=60)
    title_frame.pack(fill="x", pady=(0, 20))
    title_frame.pack_propagate(False)
    
    tk.Label(title_frame, text="👥 ANALYSE DES CLIENTS", 
             font=("Arial", 18, "bold"), fg="white", bg="#34495e").pack(pady=15)
    
    # إطار الكروت الإحصائية
    cards_frame = tk.Frame(stats_frame)
    cards_frame.pack(fill="x", pady=10)
    
    def create_stat_card(parent, title, value, color, icon="👤"):
        """إنشاء بطاقة إحصائية"""
        card = tk.Frame(parent, bg=color, relief=tk.RAISED, borderwidth=2, 
                       padx=20, pady=15, highlightbackground="#bdc3c7", 
                       highlightthickness=1)
        
        # الأيقونة
        icon_frame = tk.Frame(card, bg=color)
        icon_frame.pack(side="left", padx=(0, 15))
        tk.Label(icon_frame, text=icon, bg=color, font=("Arial", 28), 
                fg="white").pack()
        
        # المعلومات
        info_frame = tk.Frame(card, bg=color)
        info_frame.pack(side="left")
        
        tk.Label(info_frame, text=title, bg=color, fg="white", 
                font=("Arial", 11)).pack(anchor="w")
        tk.Label(info_frame, text=str(value), bg=color, fg="white", 
                font=("Arial", 22, "bold")).pack(anchor="w")
        
        return card
    
    # تحميل الإحصائيات
    def load_stats():
        try:
            customers = get_customers()
            total_customers = len(customers)
            
            # حساب العملاء مع بيانات اتصال كاملة
            customers_with_contact = sum(1 for c in customers if c[2] and c[3])
            contact_percentage = (customers_with_contact / total_customers * 100) if total_customers > 0 else 0
            
            # تحديث البطاقات
            for widget in cards_frame.winfo_children():
                widget.destroy()
            
            # البطاقة 1: إجمالي العملاء
            card1 = create_stat_card(cards_frame, "Clients Totaux", 
                                    total_customers, "#3498db", "👥")
            card1.pack(side="left", padx=10, fill="both", expand=True)
            
            # البطاقة 2: العملاء مع اتصال كامل
            card2 = create_stat_card(cards_frame, "Contacts Complets", 
                                    f"{contact_percentage:.1f}%", "#2ecc71", "📞")
            card2.pack(side="left", padx=10, fill="both", expand=True)
            
            # البطاقة 3: بيانات العينة
            card3 = create_stat_card(cards_frame, "Clients Actifs", 
                                    total_customers, "#9b59b6", "✅")
            card3.pack(side="left", padx=10, fill="both", expand=True)
            
        except Exception as e:
            print(f"Erreur chargement stats clients: {e}")
    
    load_stats()
    
    # قائمة العملاء الجدد
    tk.Label(stats_frame, text="🆕 CLIENTS RÉCENTS", 
             font=("Arial", 14, "bold"), fg="#2c3e50", bg="#f8f9fa").pack(pady=(20, 10))
    
    recent_frame = tk.Frame(stats_frame, bg="white", relief=tk.SUNKEN, 
                           borderwidth=1, padx=10, pady=10)
    recent_frame.pack(fill="both", expand=True, pady=10)
    
    # Treeview للعملاء الجدد
    cols_recent = ("id", "name", "email", "phone", "status")
    tree_recent = ttk.Treeview(recent_frame, columns=cols_recent, show="headings", height=6)
    
    for c, h in [("id","ID"), ("name","Nom"), ("email","Email"), 
                 ("phone","Téléphone"), ("status","Statut")]:
        tree_recent.heading(c, text=h)
        tree_recent.column(c, width=70 if c=="id" else 130, anchor="center")
    
    vsb_recent = ttk.Scrollbar(recent_frame, orient="vertical", command=tree_recent.yview)
    tree_recent.configure(yscrollcommand=vsb_recent.set)
    tree_recent.pack(side="left", fill="both", expand=True)
    vsb_recent.pack(side="right", fill="y")
    
    def load_recent_customers():
        for item in tree_recent.get_children():
            tree_recent.delete(item)
        
        try:
            customers = get_customers()
            # أخذ آخر 5 عملاء
            recent = customers[-5:] if len(customers) > 5 else customers
            
            for cust in reversed(recent):  # الأحدث أولاً
                status = "✅ Complet" if cust[2] and cust[3] else "⚠️ Incomplet"
                tree_recent.insert("", "end", values=cust + (status,))
                
        except Exception as e:
            print(f"Erreur chargement clients récents: {e}")
    
    load_recent_customers()
    
    # أزرار التحكم
    btn_frame_stats = tk.Frame(stats_frame, bg="#f8f9fa")
    btn_frame_stats.pack(pady=15)
    
    tk.Button(btn_frame_stats, text="🔄 Actualiser Stats", 
              command=lambda: [load_stats(), load_recent_customers()],
              bg="#3498db", fg="white", font=("Arial", 10),
              padx=15, pady=8).pack(side="left", padx=5)
    
    tk.Button(btn_frame_stats, text="📋 Voir Tous les Clients", 
              command=lambda: notebook.select(1),
              bg="#2ecc71", fg="white", font=("Arial", 10),
              padx=15, pady=8).pack(side="left", padx=5)

    # ===== Tab 2: قائمة العملاء مع البحث والتعديل =====
    list_frame = tk.Frame(tab_list, padx=15, pady=15)
    list_frame.pack(fill="both", expand=True)
    
    # شريط البحث والتحكم
    control_frame = tk.Frame(list_frame)
    control_frame.pack(fill="x", pady=(0, 15))
    
    # بحث
    search_frame = tk.Frame(control_frame)
    search_frame.pack(side="left")
    
    tk.Label(search_frame, text="🔍 Rechercher:", font=("Arial", 11)).pack(side="left", padx=(0, 5))
    search_var = tk.StringVar()
    search_entry = tk.Entry(search_frame, textvariable=search_var, width=30, 
                           font=("Arial", 10))
    search_entry.pack(side="left", padx=5)
    
    def perform_search():
        keyword = search_var.get().strip()
        for item in tree.get_children():
            tree.delete(item)
        
        try:
            if keyword:
                results = search_customers(keyword) if hasattr(search_customers, '__call__') else get_customers()
                # تصفية يدوي إذا لم تكن دالة البحث موجودة
                if not hasattr(search_customers, '__call__'):
                    all_customers = get_customers()
                    results = [c for c in all_customers if keyword.lower() in c[1].lower()]
            else:
                results = get_customers()
            
            for row in results:
                tree.insert("", "end", values=row)
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur de recherche: {e}")
    
    tk.Button(search_frame, text="Rechercher", command=perform_search,
              bg="#3498db", fg="white", font=("Arial", 10)).pack(side="left", padx=5)
    
    # أزرار التحكم
    action_frame = tk.Frame(control_frame)
    action_frame.pack(side="right")
    
    # Treeview لقائمة العملاء
    cols = ("id", "name", "email", "phone")
    tree = ttk.Treeview(list_frame, columns=cols, show="headings", height=15)
    
    for c, h in [("id","ID"), ("name","Nom Complet"), ("email","Adresse Email"), 
                 ("phone","Téléphone")]:
        tree.heading(c, text=h)
        tree.column(c, width=80 if c=="id" else 180, anchor="w")
    
    # إضافة Scrollbar
    vsb = ttk.Scrollbar(list_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)
    
    # إطار جانبي للأزرار
    sidebar = tk.Frame(list_frame)
    sidebar.pack(side="right", fill="y", padx=(10, 0))
    
    tree.pack(side="left", fill="both", expand=True)
    vsb.pack(side="left", fill="y")
    
    # تحميل العملاء
    def load_customers():
        for item in tree.get_children():
            tree.delete(item)
        try:
            for row in get_customers():
                tree.insert("", "end", values=row)
        except Exception as e:
            print("Error loading customers:", e)
    
    load_customers()
    
    # وظائف التعديل والحذف
    def edit_selected():
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Sélection", "Sélectionnez un client à modifier")
            return
        
        item = tree.item(selection[0])
        values = item['values']
        
        # نافذة التعديل
        edit_window = tk.Toplevel(parent)
        edit_window.title(f"Modifier Client: {values[1]}")
        edit_window.geometry("450x350")
        edit_window.resizable(False, False)
        
        # تخصيص النافذة
        edit_window.configure(bg="#ecf0f1")
        
        header_frame = tk.Frame(edit_window, bg="#2c3e50", height=50)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        tk.Label(header_frame, text=f"📝 Modifier: {values[1]}", 
                font=("Arial", 14, "bold"), fg="white", bg="#2c3e50").pack(pady=10)
        
        form_frame = tk.Frame(edit_window, padx=30, pady=20, bg="#ecf0f1")
        form_frame.pack(fill="both", expand=True)
        
        # حقول التعديل
        fields = [
            ("Nom Complet:", 0, values[1]),
            ("Adresse Email:", 1, values[2]),
            ("Téléphone:", 2, values[3])
        ]
        
        entry_vars = []
        for label_text, row, default_value in fields:
            tk.Label(form_frame, text=label_text, font=("Arial", 11), 
                    bg="#ecf0f1").grid(row=row, column=0, sticky="e", pady=12, padx=(0, 10))
            var = tk.StringVar(value=default_value)
            entry_vars.append(var)
            tk.Entry(form_frame, textvariable=var, font=("Arial", 11), 
                    width=30).grid(row=row, column=1, pady=12)
        
        def save_changes():
            try:
                new_name = entry_vars[0].get().strip()
                new_email = entry_vars[1].get().strip()
                new_phone = entry_vars[2].get().strip()
                
                if not new_name:
                    messagebox.showwarning("Erreur", "Le nom est obligatoire")
                    return
                
                update_customer(values[0], new_name, new_email, new_phone)
                tree.item(selection[0], values=(values[0], new_name, new_email, new_phone))
                
                messagebox.showinfo("Succès", "✅ Client modifié avec succès!")
                edit_window.destroy()
                load_recent_customers()  # تحديث الإحصائيات
                
            except Exception as e:
                messagebox.showerror("Erreur", f"❌ Erreur de modification: {e}")
        
        # أزرار الحفظ والإلغاء
        btn_frame = tk.Frame(form_frame, bg="#ecf0f1")
        btn_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        tk.Button(btn_frame, text="💾 Enregistrer", command=save_changes,
                 bg="#27ae60", fg="white", font=("Arial", 11, "bold"),
                 padx=25, pady=8).pack(side="left", padx=10)
        
        tk.Button(btn_frame, text="❌ Annuler", command=edit_window.destroy,
                 bg="#e74c3c", fg="white", font=("Arial", 11),
                 padx=25, pady=8).pack(side="left", padx=10)
    
    def delete_selected():
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Sélection", "Sélectionnez un client à supprimer")
            return
        
        item = tree.item(selection[0])
        values = item['values']
        
        response = messagebox.askyesno("Confirmation", 
                                      f"Êtes-vous sûr de vouloir supprimer le client:\n\n"
                                      f"📛 Nom: {values[1]}\n"
                                      f"📧 Email: {values[2]}\n"
                                      f"📞 Téléphone: {values[3]}\n\n"
                                      f"Cette action est irréversible!")
        
        if response:
            try:
                delete_customer(values[0])
                tree.delete(selection[0])
                messagebox.showinfo("Succès", "✅ Client supprimé avec succès")
                load_recent_customers()  # تحديث الإحصائيات
                load_stats()  # تحديث الإحصائيات
            except Exception as e:
                messagebox.showerror("Erreur", f"❌ Erreur de suppression: {e}")
    
    # أزرار التحكم في الشريط الجانبي
    control_buttons = [
        ("✏️ Modifier", edit_selected, "#3498db"),
        ("🗑️ Supprimer", delete_selected, "#e74c3c"),
        ("🔄 Actualiser", load_customers, "#2ecc71"),
        ("📊 Voir Stats", lambda: notebook.select(0), "#9b59b6"),
        ("➕ Nouveau Client", lambda: notebook.select(2), "#f1c40f")
    ]
    
    for text, command, color in control_buttons:
        btn = tk.Button(sidebar, text=text, command=command,
                       bg=color, fg="white", font=("Arial", 10),
                       width=15, pady=10, relief=tk.RAISED)
        btn.pack(pady=8, padx=5)

    # ===== Tab 3: إضافة عميل جديد =====
    add_frame = tk.Frame(tab_add, padx=40, pady=40, bg="#ecf0f1")
    add_frame.pack(fill="both", expand=True)
    
    # العنوان
    header_frame = tk.Frame(add_frame, bg="#2c3e50", height=70)
    header_frame.pack(fill="x", pady=(0, 30))
    header_frame.pack_propagate(False)
    
    tk.Label(header_frame, text="➕ NOUVEAU CLIENT", 
             font=("Arial", 18, "bold"), fg="white", bg="#2c3e50").pack(pady=20)
    
    # نموذج الإضافة
    form_frame = tk.Frame(add_frame, bg="white", relief=tk.RAISED, 
                         borderwidth=2, padx=40, pady=30)
    form_frame.pack()
    
    tk.Label(form_frame, text="Remplissez les informations du client:", 
             font=("Arial", 12, "bold"), fg="#2c3e50", bg="white").grid(row=0, column=0, columnspan=2, pady=(0, 20))
    
    # حقول الإدخال (rows start at 1 because header uses row=0)
    fields = [
        ("Nom Complet *:", 1),
        ("Adresse Email:", 2),
        ("Téléphone:", 3)
    ]
    
    name_var = tk.StringVar()
    email_var = tk.StringVar()
    phone_var = tk.StringVar()
    
    entry_vars = [name_var, email_var, phone_var]
    
    for i, (label_text, row) in enumerate(fields):
        tk.Label(form_frame, text=label_text, font=("Arial", 11), 
                bg="white", fg="#2c3e50").grid(row=row, column=0, 
                sticky="e", pady=15, padx=(0, 15))
        
        entry = tk.Entry(form_frame, textvariable=entry_vars[i], 
                        font=("Arial", 11), width=35, bg="#f8f9fa",
                        relief=tk.SUNKEN, borderwidth=1)
        entry.grid(row=row, column=1, pady=15)
        
        # وضع المؤشر على حقل الاسم تلقائياً
        if i == 0:
            entry.focus_set()    
    def add_to_tree(customer, item_id=None):
        if item_id is None:
            new_id = len(tree.get_children()) + 1
        else:
            new_id = item_id
        tree.insert("", "end", values=(new_id, customer["name"], customer["email"], customer["phone"]))
    
    def submit_customer():
        name = name_var.get().strip()
        email = email_var.get().strip()
        phone = phone_var.get().strip()
        
        if not name:
            messagebox.showwarning("Erreur", "❌ Le nom du client est obligatoire")
            return
        
        # التحقق من صحة البريد الإلكتروني (اختياري)
        if email and "@" not in email:
            if not messagebox.askyesno("Avertissement", 
                                      "L'adresse email semble invalide. Voulez-vous continuer?"):
                return
        
        try:
            # إضافة إلى قاعدة البيانات
            new_id = add_customer(name, email, phone)
            
            # إضافة إلى Treeview
            customer_data = {"name": name, "email": email, "phone": phone}
            add_to_tree(customer_data, item_id=new_id)
            
            # تحديث الإحصائيات
            load_recent_customers()
            load_stats()
            
            # رسالة نجاح
            messagebox.showinfo("Succès", f"✅ Client '{name}' ajouté avec succès!\n\n"
                                f"📧 Email: {email if email else 'Non spécifié'}\n"
                                f"📞 Téléphone: {phone if phone else 'Non spécifié'}")
            
            # تفريغ الحقول
            name_var.set("")
            email_var.set("")
            phone_var.set("")
            
            # التركيز على حقل الاسم
            for widget in form_frame.winfo_children():
                if isinstance(widget, tk.Entry):
                    widget.configure(bg="#f8f9fa")
            
            # الانتقال إلى قائمة العملاء
            notebook.select(1)
            
        except Exception as e:
            messagebox.showerror("Erreur", f"❌ Échec d'ajout du client: {str(e)}")
    
    # أزرار التحكم
    button_frame = tk.Frame(form_frame, bg="white")
    button_frame.grid(row=4, column=0, columnspan=2, pady=30)
    
    tk.Button(button_frame, text="💾 Enregistrer Client", 
              command=submit_customer,
              bg="#27ae60", fg="white", font=("Arial", 12, "bold"),
              padx=25, pady=10, cursor="hand2").pack(side="left", padx=10)
    
    tk.Button(button_frame, text="🔄 Nouveau Formulaire", 
              command=lambda: [v.set("") for v in entry_vars],
              bg="#3498db", fg="white", font=("Arial", 12),
              padx=20, pady=10).pack(side="left", padx=10)
    
    tk.Button(button_frame, text="📋 Voir Liste Clients", 
              command=lambda: notebook.select(1),
              bg="#9b59b6", fg="white", font=("Arial", 12),
              padx=20, pady=10).pack(side="left", padx=10)
    
    notebook.pack(fill="both", expand=True)
    
    return notebook, tree, submit_customer