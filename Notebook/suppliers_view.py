import tkinter as tk
from tkinter import ttk, messagebox
from controllers.supplier_controller import add_supplier, get_suppliers, update_supplier, delete_supplier, search_suppliers

def create_suppliers_notebook(parent, on_add=None):
    notebook = ttk.Notebook(parent)
    
    # إنشاء 3 تبويبات
    tab_stats = tk.Frame(notebook)      # Tab 1: الإحصائيات
    tab_list = tk.Frame(notebook)       # Tab 2: قائمة الموردين
    tab_add = tk.Frame(notebook)        # Tab 3: إضافة مورد
    
    notebook.add(tab_stats, text="📊 Statistiques Fournisseurs")
    notebook.add(tab_list, text="📋 Liste des Fournisseurs")
    notebook.add(tab_add, text="➕ Ajouter Fournisseur")

    # ===== Tab 1: الإحصائيات والتحليلات =====
    stats_frame = tk.Frame(tab_stats, padx=8, pady=8, bg="#f5f7fa")
    stats_frame.pack(fill="both", expand=True)
    
    # العنوان (مضغوط)
    title_frame = tk.Frame(stats_frame, bg="#16a085", height=48)
    title_frame.pack(fill="x", pady=(0, 12))
    title_frame.pack_propagate(False)
    
    tk.Label(title_frame, text="🏢 ANALYSE DES FOURNISSEURS", 
             font=("Arial", 14, "bold"), fg="white", bg="#16a085").pack(pady=10)
    
    # إطار الكروت الإحصائية
    cards_frame = tk.Frame(stats_frame)
    cards_frame.pack(fill="x", pady=6)
    
    def create_stat_card(parent, title, value, color, icon="🏢"):
        """إنشاء بطاقة إحصائية"""
        card = tk.Frame(parent, bg=color, relief=tk.RAISED, borderwidth=1, 
                       padx=12, pady=12, highlightbackground="#a3d9b1", 
                       highlightthickness=1)
        
        # الأيقونة
        icon_frame = tk.Frame(card, bg=color)
        icon_frame.pack(side="left", padx=(0, 12))
        tk.Label(icon_frame, text=icon, bg=color, font=("Arial", 24), 
                fg="white").pack()
        
        # المعلومات
        info_frame = tk.Frame(card, bg=color)
        info_frame.pack(side="left")
        
        tk.Label(info_frame, text=title, bg=color, fg="white", 
                font=("Arial", 10)).pack(anchor="w")
        tk.Label(info_frame, text=str(value), bg=color, fg="white", 
                font=("Arial", 18, "bold")).pack(anchor="w")
        
        return card
    
    # تحميل الإحصائيات
    def load_stats():
        try:
            suppliers = get_suppliers()
            total_suppliers = len(suppliers)
            
            # حساب الموردين مع بيانات اتصال كاملة
            suppliers_with_contact = sum(1 for s in suppliers if s[2] and s[3])
            contact_percentage = (suppliers_with_contact / total_suppliers * 100) if total_suppliers > 0 else 0
            
            # تحديث البطاقات
            for widget in cards_frame.winfo_children():
                widget.destroy()
            
            # البطاقة 1: إجمالي الموردين
            card1 = create_stat_card(cards_frame, "Fournisseurs Totaux", 
                                    total_suppliers, "#1abc9c", "🏢")
            card1.pack(side="left", padx=12, fill="both", expand=True)
            
            # البطاقة 2: الموردين مع اتصال كامل
            card2 = create_stat_card(cards_frame, "Contacts Complets", 
                                    f"{contact_percentage:.1f}%", "#2ecc71", "📞")
            card2.pack(side="left", padx=12, fill="both", expand=True)
            
            # البطاقة 3: موردين نشطين
            card3 = create_stat_card(cards_frame, "Fournisseurs Actifs", 
                                    total_suppliers, "#3498db", "✅")
            card3.pack(side="left", padx=12, fill="both", expand=True)
            
        except Exception as e:
            print(f"Erreur chargement stats fournisseurs: {e}")
    
    load_stats()
    
    # قائمة الموردين الجدد
    tk.Label(stats_frame, text="🆕 FOURNISSEURS RÉCENTS", 
             font=("Arial", 14, "bold"), fg="#2c3e50", bg="#f5f7fa").pack(pady=(25, 10))
    
    recent_frame = tk.Frame(stats_frame, bg="white", relief=tk.SUNKEN, 
                           borderwidth=1, padx=8, pady=8)
    recent_frame.pack(fill="both", expand=True, pady=6)
    
    # Treeview للموردين الجدد
    cols_recent = ("id", "name", "email", "phone", "status")
    tree_recent = ttk.Treeview(recent_frame, columns=cols_recent, show="headings", height=4)
    
    for c, h in [("id","ID"), ("name","Nom"), ("email","Email"), 
                 ("phone","Téléphone"), ("status","Statut")]:
        tree_recent.heading(c, text=h)
        tree_recent.column(c, width=70 if c=="id" else 140, anchor="center")
    
    vsb_recent = ttk.Scrollbar(recent_frame, orient="vertical", command=tree_recent.yview)
    tree_recent.configure(yscrollcommand=vsb_recent.set)
    tree_recent.pack(side="left", fill="both", expand=True)
    vsb_recent.pack(side="right", fill="y")
    
    def load_recent_suppliers():
        for item in tree_recent.get_children():
            tree_recent.delete(item)
        
        try:
            suppliers = get_suppliers()
            # أخذ آخر 5 موردين
            recent = suppliers[-5:] if len(suppliers) > 5 else suppliers
            
            for sup in reversed(recent):  # الأحدث أولاً
                status = "✅ Complet" if sup[2] and sup[3] else "⚠️ Incomplet"
                tree_recent.insert("", "end", values=sup + (status,))
                
        except Exception as e:
            print(f"Erreur chargement fournisseurs récents: {e}")
    
    load_recent_suppliers()
    
    # أزرار التحكم
    btn_frame_stats = tk.Frame(stats_frame, bg="#f5f7fa")
    btn_frame_stats.pack(pady=8)
    
    tk.Button(btn_frame_stats, text="🔄 Actualiser", 
              command=lambda: [load_stats(), load_recent_suppliers()],
              bg="#1abc9c", fg="white", font=("Arial", 9, "bold"),
              padx=12, pady=6).pack(side="left", padx=6)
    
    tk.Button(btn_frame_stats, text="📋 Voir Fournisseurs", 
              command=lambda: notebook.select(1),
              bg="#3498db", fg="white", font=("Arial", 9, "bold"),
              padx=12, pady=6).pack(side="left", padx=6)

    # ===== Tab 2: قائمة الموردين مع البحث والتعديل =====
    list_frame = tk.Frame(tab_list, padx=20, pady=20)
    list_frame.pack(fill="both", expand=True)
    
    # شريط البحث والتحكم
    control_frame = tk.Frame(list_frame)
    control_frame.pack(fill="x", pady=(0, 20))
    
    # بحث
    search_frame = tk.Frame(control_frame)
    search_frame.pack(side="left")
    
    tk.Label(search_frame, text="🔍 Rechercher:", font=("Arial", 11)).pack(side="left", padx=(0, 8))
    search_var = tk.StringVar()
    search_entry = tk.Entry(search_frame, textvariable=search_var, width=35, 
                           font=("Arial", 11), relief=tk.SUNKEN, borderwidth=1)
    search_entry.pack(side="left", padx=5)
    
    def perform_search():
        keyword = search_var.get().strip()
        for item in tree.get_children():
            tree.delete(item)
        
        try:
            if keyword:
                results = search_suppliers(keyword) if hasattr(search_suppliers, '__call__') else get_suppliers()
                # تصفية يدوي إذا لم تكن دالة البحث موجودة
                if not hasattr(search_suppliers, '__call__'):
                    all_suppliers = get_suppliers()
                    results = [s for s in all_suppliers if keyword.lower() in s[1].lower()]
            else:
                results = get_suppliers()
            
            for row in results:
                tree.insert("", "end", values=row)
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur de recherche: {e}")
    
    tk.Button(search_frame, text="Rechercher", command=perform_search,
              bg="#1abc9c", fg="white", font=("Arial", 11),
              padx=15).pack(side="left", padx=5)
    
    # أزرار التحكم
    action_frame = tk.Frame(control_frame)
    action_frame.pack(side="right")
    
    # Treeview لقائمة الموردين
    cols = ("id", "name", "email", "phone")
    tree = ttk.Treeview(list_frame, columns=cols, show="headings", height=18)
    
    for c, h in [("id","ID"), ("name","Nom du Fournisseur"), 
                 ("email","Adresse Email"), ("phone","Numéro Téléphone")]:
        tree.heading(c, text=h)
        tree.column(c, width=80 if c=="id" else 200, anchor="w")
    
    # إضافة Scrollbar
    vsb = ttk.Scrollbar(list_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)
    
    # إطار جانبي للأزرار
    sidebar = tk.Frame(list_frame, bg="#ecf0f1", relief=tk.RAISED, borderwidth=1)
    sidebar.pack(side="right", fill="y", padx=(15, 0))
    
    tree.pack(side="left", fill="both", expand=True)
    vsb.pack(side="left", fill="y")
    
    # تحميل الموردين
    def load_suppliers():
        for item in tree.get_children():
            tree.delete(item)
        try:
            for row in get_suppliers():
                tree.insert("", "end", values=row)
        except Exception as e:
            print("Error loading suppliers:", e)
    
    load_suppliers()
    
    # وظائف التعديل والحذف
    def edit_selected():
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Sélection", "Sélectionnez un fournisseur à modifier")
            return
        
        item = tree.item(selection[0])
        values = item['values']
        
        # نافذة التعديل
        edit_window = tk.Toplevel(parent)
        edit_window.title(f"Modifier Fournisseur: {values[1]}")
        edit_window.geometry("500x400")
        edit_window.resizable(False, False)
        
        # تخصيص النافذة
        edit_window.configure(bg="#f8f9fa")
        
        header_frame = tk.Frame(edit_window, bg="#1abc9c", height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        tk.Label(header_frame, text=f"✏️ Modifier: {values[1]}", 
                font=("Arial", 16, "bold"), fg="white", bg="#1abc9c").pack(pady=15)
        
        form_frame = tk.Frame(edit_window, padx=40, pady=30, bg="#f8f9fa")
        form_frame.pack(fill="both", expand=True)
        
        # حقول التعديل
        fields = [
            ("Nom du Fournisseur *:", 0, values[1]),
            ("Adresse Email:", 1, values[2]),
            ("Téléphone:", 2, values[3])
        ]
        
        entry_vars = []
        for label_text, row, default_value in fields:
            tk.Label(form_frame, text=label_text, font=("Arial", 12), 
                    bg="#f8f9fa", fg="#2c3e50").grid(row=row, column=0, 
                    sticky="e", pady=15, padx=(0, 15))
            var = tk.StringVar(value=default_value)
            entry_vars.append(var)
            tk.Entry(form_frame, textvariable=var, font=("Arial", 12), 
                    width=35, bg="white", relief=tk.SUNKEN, 
                    borderwidth=1).grid(row=row, column=1, pady=15)
        
        def save_changes():
            try:
                new_name = entry_vars[0].get().strip()
                new_email = entry_vars[1].get().strip()
                new_phone = entry_vars[2].get().strip()
                
                if not new_name:
                    messagebox.showwarning("Erreur", "❌ Le nom du fournisseur est obligatoire")
                    return
                
                update_supplier(values[0], new_name, new_email, new_phone)
                tree.item(selection[0], values=(values[0], new_name, new_email, new_phone))
                
                messagebox.showinfo("Succès", "✅ Fournisseur modifié avec succès!")
                edit_window.destroy()
                load_recent_suppliers()  # تحديث الإحصائيات
                
            except Exception as e:
                messagebox.showerror("Erreur", f"❌ Erreur de modification: {e}")
        
        # أزرار الحفظ والإلغاء
        btn_frame = tk.Frame(form_frame, bg="#f8f9fa")
        btn_frame.grid(row=3, column=0, columnspan=2, pady=30)
        
        tk.Button(btn_frame, text="💾 Enregistrer", command=save_changes,
                 bg="#27ae60", fg="white", font=("Arial", 12, "bold"),
                 padx=30, pady=12).pack(side="left", padx=15)
        
        tk.Button(btn_frame, text="❌ Annuler", command=edit_window.destroy,
                 bg="#e74c3c", fg="white", font=("Arial", 12),
                 padx=30, pady=12).pack(side="left", padx=15)
    
    def delete_selected():
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Sélection", "Sélectionnez un fournisseur à supprimer")
            return
        
        item = tree.item(selection[0])
        values = item['values']
        
        response = messagebox.askyesno("Confirmation", 
                                      f"Êtes-vous sûr de vouloir supprimer le fournisseur:\n\n"
                                      f"🏢 Nom: {values[1]}\n"
                                      f"📧 Email: {values[2]}\n"
                                      f"📞 Téléphone: {values[3]}\n\n"
                                      f"Cette action est irréversible!")
        
        if response:
            try:
                delete_supplier(values[0])
                tree.delete(selection[0])
                messagebox.showinfo("Succès", "✅ Fournisseur supprimé avec succès")
                load_recent_suppliers()  # تحديث الإحصائيات
                load_stats()  # تحديث الإحصائيات
            except Exception as e:
                messagebox.showerror("Erreur", f"❌ Erreur de suppression: {e}")
    
    # أزرار التحكم في الشريط الجانبي
    control_buttons = [
        ("✏️ Modifier", edit_selected, "#3498db"),
        ("🗑️ Supprimer", delete_selected, "#e74c3c"),
        ("🔄 Actualiser", load_suppliers, "#2ecc71"),
        ("📊 Voir Stats", lambda: notebook.select(0), "#9b59b6"),
        ("➕ Nouveau Fournisseur", lambda: notebook.select(2), "#f1c40f")
    ]
    
    for text, command, color in control_buttons:
        btn = tk.Button(sidebar, text=text, command=command,
                       bg=color, fg="white", font=("Arial", 11),
                       width=18, pady=12, relief=tk.RAISED)
        btn.pack(pady=10, padx=8)

    # ===== Tab 3: إضافة مورد جديد =====
    add_frame = tk.Frame(tab_add, padx=8, pady=8, bg="#f0f7f4")
    add_frame.pack(fill="both", expand=True)
    
    # العنوان (مزيد من التقليل)
    header_frame = tk.Frame(add_frame, bg="#16a085", height=40)
    header_frame.pack(fill="x", pady=(0, 8))
    header_frame.pack_propagate(False)
    
    tk.Label(header_frame, text="➕ NOUVEAU FOURNISSEUR", 
             font=("Arial", 13, "bold"), fg="white", bg="#16a085").pack(pady=6)
    
    # نموذج الإضافة (مضغوط)
    form_frame = tk.Frame(add_frame, bg="white", relief=tk.FLAT, 
                         borderwidth=1, padx=10, pady=8)
    form_frame.pack(pady=6)
    
    # عنوان النموذج باستخدام grid لتجنب مزج pack/grid
    tk.Label(form_frame, text="Informations du Fournisseur", 
             font=("Arial", 10, "bold"), fg="#2c3e50", bg="white").grid(row=0, column=0, columnspan=2, pady=(0, 8))
    
    # حقول الإدخال (نستخدم أرقام صفوف نسبية بحيث تبدأ بعد العنوان)
    fields = [
        "Nom du Fournisseur *:",
        "Adresse Email:",
        "Téléphone:"
    ]
    
    name_var = tk.StringVar()
    email_var = tk.StringVar()
    phone_var = tk.StringVar()
    
    entry_vars = [name_var, email_var, phone_var]
    
    for i, label_text in enumerate(fields):
        row = i + 1
        tk.Label(form_frame, text=label_text, font=("Arial", 10), 
                bg="white", fg="#2c3e50").grid(row=row, column=0, 
                sticky="e", pady=6, padx=(0, 8))
        
        entry = tk.Entry(form_frame, textvariable=entry_vars[i], 
                        font=("Arial", 10), width=28, bg="#f8f9fa",
                        relief=tk.SUNKEN, borderwidth=1)
        entry.grid(row=row, column=1, pady=6)
        
        # وضع المؤشر على حقل الاسم تلقائياً
        if i == 0:
            entry.focus_set()
    
    def add_to_tree(supplier, item_id=None):
        if item_id is None:
            new_id = len(tree.get_children()) + 1
        else:
            new_id = item_id
        tree.insert("", "end", values=(new_id, supplier["name"], supplier["email"], supplier["phone"]))
    
    def submit_supplier():
        name = name_var.get().strip()
        email = email_var.get().strip()
        phone = phone_var.get().strip()
        
        if not name:
            messagebox.showwarning("Erreur", "❌ Le nom du fournisseur est obligatoire")
            return
        
        # التحقق من صحة البريد الإلكتروني (اختياري)
        if email and "@" not in email:
            if not messagebox.askyesno("Avertissement", 
                                      "L'adresse email semble invalide. Voulez-vous continuer?"):
                return
        
        try:
            # إضافة إلى قاعدة البيانات
            new_id = add_supplier(name, email, phone)
            
            # إضافة إلى Treeview
            supplier_data = {"name": name, "email": email, "phone": phone}
            add_to_tree(supplier_data, item_id=new_id)
            
            # تحديث الإحصائيات
            load_recent_suppliers()
            load_stats()
            
            # رسالة نجاح
            messagebox.showinfo("Succès", f"✅ Fournisseur '{name}' ajouté avec succès!\n\n"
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
            
            # الانتقال إلى قائمة الموردين
            notebook.select(1)
            
        except Exception as e:
            messagebox.showerror("Erreur", f"❌ Échec d'ajout du fournisseur: {str(e)}")
    
    # أزرار التحكم
    button_frame = tk.Frame(form_frame, bg="white")
    # الصف يجب أن يأتي بعد حقول الإدخال
    button_frame.grid(row=len(fields)+1, column=0, columnspan=2, pady=8)
    
    tk.Button(button_frame, text="💾 Enregistrer", 
              command=submit_supplier,
              bg="#27ae60", fg="white", font=("Arial", 10, "bold"),
              padx=10, pady=6, cursor="hand2").pack(side="left", padx=6)
    
    tk.Button(button_frame, text="🔄 Nouveau", 
              command=lambda: [v.set("") for v in entry_vars],
              bg="#3498db", fg="white", font=("Arial", 10),
              padx=8, pady=6).pack(side="left", padx=6)
    
    tk.Button(button_frame, text="📋 Liste", 
              command=lambda: notebook.select(1),
              bg="#9b59b6", fg="white", font=("Arial", 10),
              padx=8, pady=6).pack(side="left", padx=6)
    
    notebook.pack(fill="both", expand=True)
    
    return notebook, tree, submit_supplier