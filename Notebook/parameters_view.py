import tkinter as tk
from tkinter import ttk, messagebox
from controllers.stock_controller import get_stock_movements
from controllers.product_controller import get_products, get_parameter_by_key
from controllers.supplier_controller import get_suppliers
from controllers.customer_controller import get_customers
from controllers.settings_controller import (
    get_parameters,
    add_parameter,
    update_parameter,
    delete_parameter,
)
from controllers.user_controller import get_users, add_user, delete_user
import os
from datetime import datetime


def create_parameters_notebook(parent):
    notebook = ttk.Notebook(parent)

    # -------------------------------------------------
    #  Tab 1 : Factures / Invoices
    # -------------------------------------------------
    tab_invoices = tk.Frame(notebook)
    notebook.add(tab_invoices, text="Factures")

    # ----- Layout left / right -----
    left = tk.Frame(tab_invoices)
    left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)

    right = tk.Frame(tab_invoices, width=360)
    right.pack(side=tk.RIGHT, fill=tk.Y, padx=8, pady=8)
    right.pack_propagate(False)

    # ------------------- Filters -------------------
    filt_frame = tk.Frame(left)
    filt_frame.pack(fill="x", pady=(0, 8))

    tk.Label(filt_frame, text="Date du (YYYY-MM-DD)").grid(
        row=0, column=0, padx=4, sticky="w"
    )
    date_from_var = tk.StringVar()
    tk.Entry(filt_frame, textvariable=date_from_var, width=12).grid(
        row=0, column=1, padx=4
    )

    tk.Label(filt_frame, text="au").grid(row=0, column=2, padx=4)
    date_to_var = tk.StringVar()
    tk.Entry(filt_frame, textvariable=date_to_var, width=12).grid(
        row=0, column=3, padx=4
    )

    tk.Label(filt_frame, text="Type").grid(row=1, column=0, pady=6, sticky="w")
    filter_type_var = tk.StringVar(value="Tous")
    ttk.Combobox(
        filt_frame,
        textvariable=filter_type_var,
        values=["Tous", "Achat", "Vente"],
        state="readonly",
        width=10,
    ).grid(row=1, column=1, padx=4)

    tk.Label(filt_frame, text="Produit").grid(row=1, column=2, pady=6, sticky="w")
    product_var = tk.StringVar()
    prod_names = [p[1] for p in get_products()]
    ttk.Combobox(
        filt_frame,
        textvariable=product_var,
        values=[""] + prod_names,
        state="readonly",
        width=20,
    ).grid(row=1, column=3, padx=4)

    tk.Button(
        filt_frame,
        text="🔍 Rechercher",
        command=lambda: load_invoices(),
        bg="#3498db",
        fg="white",
    ).grid(row=0, column=4, rowspan=2, padx=8)

    # ------------------- Treeview --------------------
    cols = (
        "id",
        "produit",
        "quantite",
        "type",
        "prix",
        "date",
        "partenaire",
    )
    inv_tree = ttk.Treeview(
        left, columns=cols, show="headings", height=16
    )
    for c, h in [
        ("id", "ID"),
        ("produit", "Produit"),
        ("quantite", "Quantité"),
        ("type", "Type"),
        ("prix", "Prix (MAD)"),
        ("date", "Date"),
        ("partenaire", "Partenaire"),
    ]:
        inv_tree.heading(c, text=h)
        inv_tree.column(c, width=80 if c == "id" else 140, anchor="center")

    vsb_inv = ttk.Scrollbar(left, orient="vertical", command=inv_tree.yview)
    inv_tree.configure(yscrollcommand=vsb_inv.set)
    inv_tree.pack(side="left", fill="both", expand=True)
    vsb_inv.pack(side="left", fill="y")

    # مـخـزن المؤقت لتقابل كل حركة مع رقمها لتسهيل استرجاع التفاصيل
    movement_map = {}

    # -------------------------------------------------
    #  وظائف مساعدة
    # -------------------------------------------------
    def cleanup_old_export_params():
        """حذف أي معلمات “export” قديمة لا نعتمد عليها الآن."""
        try:
            for pid, key, _ in get_parameters():
                if key in ("export_invoice_pdf", "export_invoice_excel"):
                    delete_parameter(pid)
        except Exception:
            pass

    def load_invoices():
        """إعادة تحميل الفواتير بحسب الفلاتر الحالية."""
        inv_tree.delete(*inv_tree.get_children())
        movement_map.clear()
        try:
            movements = get_stock_movements()
            for m in movements:
                mid = m[0]
                prod = m[1]
                qty = m[2]
                mtype = m[3]
                prix = m[4]
                date = m[5][:10] if m[5] else ""
                partner = m[6] or ""

                # ---- الفلاتر ----
                if filter_type_var.get() != "Tous" and mtype != filter_type_var.get():
                    continue
                if product_var.get() and product_var.get() != prod:
                    continue

                # ---- الفلترة حسب التاريخ ----
                try:
                    if date_from_var.get() and date < date_from_var.get():
                        continue
                    if date_to_var.get() and date > date_to_var.get():
                        continue
                except Exception:
                    pass

                movement_map[mid] = m
                inv_tree.insert(
                    "",
                    "end",
                    values=(
                        mid,
                        prod,
                        f"{qty}",
                        mtype,
                        f"{prix:.2f}",
                        date,
                        partner,
                    ),
                )
        except Exception as e:
            messagebox.showerror(
                "Erreur", f"Impossible de charger les mouvements : {e}"
            )

    # -------------------------------------------------
    #  توليد PDF للخطوط المختارة
    # -------------------------------------------------
    def generate_invoice_pdf():
        sel = inv_tree.selection()
        if not sel:
            messagebox.showwarning(
                "Sélection vide",
                "Sélectionnez au moins une ligne pour générer la facture",
            )
            return

        rows = []
        total = 0.0
        for it in sel:
            vals = inv_tree.item(it)["values"]
            mid = vals[0]
            m = movement_map.get(mid)
            if not m:
                continue
            qty = abs(m[2])
            prix = m[4]
            line_total = qty * prix
            total += line_total
            rows.append((m[1], qty, f"{prix:.2f}", f"{line_total:.2f}"))

        # استيراد reportlab
        try:
            from reportlab.platypus import (
                SimpleDocTemplate,
                Table,
                TableStyle,
                Paragraph,
                Spacer,
            )
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet
        except Exception:
            messagebox.showerror(
                "Module manquant",
                "Le module 'reportlab' est requis. Installez‑le : pip install reportlab",
            )
            return

        # إعداد الملف
        if not os.path.isdir("exports"):
            os.makedirs("exports")
        filename = f"exports/facture_{datetime.now():%Y%m%d_%H%M%S}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=(595.28, 841.89))
        styles = getSampleStyleSheet()
        elems = []

        company = get_parameter_by_key("Samir ait abbi") or "ElectroStock"
        elems.append(Paragraph(company, styles["Title"]))
        elems.append(Spacer(1, 12))
        elems.append(
            Paragraph(
                f"Date : {datetime.now():%Y-%m-%d}", styles["Normal"]
            )
        )
        elems.append(Spacer(1, 12))

        data = [("Produit", "Quantité", "Prix Unitaire", "Total")]
        data.extend(rows)
        data.append(("", "", "Total Facture :", f"{total:.2f}"))

        table = Table(data, colWidths=[200, 80, 80, 80])
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("ALIGN", (1, 1), (-1, -1), "CENTER"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ]
            )
        )
        elems.append(table)

        try:
            doc.build(elems)
            messagebox.showinfo("Succès", f"PDF généré : {filename}")
            print(filename)
            try:
                os.startfile(filename)  # Windows only
            except Exception:
                pass
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de créer le PDF : {e}")

    # -------------------------------------------------
    #  توليد CSV للخطوط المختارة
    # -------------------------------------------------
    def export_csv():
        sel = inv_tree.selection()
        if not sel:
            messagebox.showwarning(
                "Sélection vide",
                "Sélectionnez au moins une ligne pour exporter",
            )
            return

        if not os.path.isdir("exports"):
            os.makedirs("exports")
        filename = f"exports/facture_{datetime.now():%Y%m%d_%H%M%S}.csv"

        try:
            import csv

            with open(
                filename, "w", newline="", encoding="utf-8"
            ) as f:
                writer = csv.writer(f)
                writer.writerow(
                    ["Produit", "Quantité", "Prix Unitaire", "Total"]
                )
                for it in sel:
                    vals = inv_tree.item(it)["values"]
                    mid = vals[0]
                    m = movement_map.get(mid)
                    if not m:
                        continue
                    qty = abs(m[2])
                    prix = m[4]
                    writer.writerow(
                        [m[1], qty, f"{prix:.2f}", f"{qty * prix:.2f}"]
                    )
            messagebox.showinfo("Succès", f"CSV exporté : {filename}")
            print(filename)
            try:
                os.startfile(filename)  # Windows only
            except Exception:
                pass
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible d'exporter le CSV : {e}")

    # -------------------------------------------------
    #  زرّ توليد تقرير PDF كامل (جميع الفواتير الظاهرة)
    # -------------------------------------------------
    def generate_full_report_pdf():
        """إنشاء تقرير PDF شامل لكافة الفواتير الظاهرة في `inv_tree`."""
        if not inv_tree.get_children():
            messagebox.showwarning(
                "Aucune donnée",
                "Le tableau ne contient aucune ligne à exporter.",
            )
            return

        rows = []
        total_facture = 0.0
        for it in inv_tree.get_children():
            vals = inv_tree.item(it)["values"]
            mid = vals[0]
            m = movement_map.get(mid)
            if not m:
                continue
            qty = abs(m[2])
            prix = m[4]
            line_total = qty * prix
            total_facture += line_total
            rows.append((m[1], qty, f"{prix:.2f}", f"{line_total:.2f}"))

        # استيراد reportlab
        try:
            from reportlab.platypus import (
                SimpleDocTemplate,
                Table,
                TableStyle,
                Paragraph,
                Spacer,
            )
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet
        except Exception:
            messagebox.showerror(
                "Module manquant",
                "Le module 'reportlab' est requis. Installez‑le : pip install reportlab",
            )
            return

        # إعداد الملف
        if not os.path.isdir("exports"):
            os.makedirs("exports")
        filename = f"exports/rapport_{datetime.now():%Y%m%d_%H%M%S}.pdf"
        print(filename)
        doc = SimpleDocTemplate(filename, pagesize=(595.28, 841.89))
        styles = getSampleStyleSheet()
        elems = []

        company = get_parameter_by_key("ElectroStock") or "ElectroStock"
        elems.append(Paragraph(company, styles["Title"]))
        elems.append(Spacer(1, 12))
        elems.append(
            Paragraph(
                f"Date du rapport : {datetime.now():%Y-%m-%d %H:%M}",
                styles["Normal"],
            )
        )
        elems.append(Spacer(1, 12))

        data = [("Produit", "Quantité", "Prix Unitaire (MAD)", "Total (MAD)")]
        data.extend(rows)
        data.append(("", "", "Total Facture :", f"{total_facture:.2f}"))

        table = Table(data, colWidths=[200, 80, 80, 80])
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("ALIGN", (1, 1), (-1, -1), "CENTER"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ]
            )
        )
        elems.append(table)

        try:
            doc.build(elems)
            messagebox.showinfo("Succès", f"PDF du rapport généré : {filename}")
            try:
                os.startfile(filename)
            except Exception:
                pass
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de créer le PDF du rapport : {e}")

    # -------------------------------------------------
    #  لوحة الأزرار (الجانب الأيمن)
    # -------------------------------------------------
    tk.Label(right, text="Actions Facture", font=("Arial", 12, "bold")).pack(
        pady=(10, 4)
    )
    tk.Button(
        right,
        text="📄 Générer PDF (sélection)",
        command=generate_invoice_pdf,
        bg="#27ae60",
        fg="white",
    ).pack(fill="x", pady=6)

    tk.Button(
        right,
        text="📥 Exporter CSV (sélection)",
        command=export_csv,
        bg="#3498db",
        fg="white",
    ).pack(fill="x", pady=6)

    # زرّ توليد تقرير PDF كامل (جميع الفواتير)
    tk.Button(
        right,
        text="📄 Générer PDF – Tout le rapport",
        command=generate_full_report_pdf,
        bg="#2c3e50",
        fg="white",
    ).pack(fill="x", pady=6)

    # -------------------------------------------------
    #  تنظيف المعاملات القديمة
    # -------------------------------------------------
    cleanup_old_export_params()

    # تحميل البيانات أولاً
    load_invoices()


    # -------------------------------------------------
    #  Tab 2 : Utilisateurs (CRUD)
    # -------------------------------------------------
    tab_users = tk.Frame(notebook)
    notebook.add(tab_users, text="Utilisateurs")

    left_u = tk.Frame(tab_users)
    left_u.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)

    right_u = tk.Frame(tab_users, width=320)
    right_u.pack(side=tk.RIGHT, fill=tk.Y, padx=8, pady=8)
    right_u.pack_propagate(False)

    cols_u = ("id", "username")
    users_tree = ttk.Treeview(
        left_u, columns=cols_u, show="headings"
    )
    for c, h in [("id", "ID"), ("username", "Nom d'utilisateur")]:
        users_tree.heading(c, text=h)
        users_tree.column(c, width=150, anchor="center")

    vsb_u = ttk.Scrollbar(left_u, orient="vertical", command=users_tree.yview)
    users_tree.configure(yscrollcommand=vsb_u.set)
    users_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    vsb_u.pack(side=tk.RIGHT, fill=tk.Y)

    tk.Label(right_u, text="Nom d'utilisateur").pack(anchor="w")
    username_var = tk.StringVar()
    tk.Entry(right_u, textvariable=username_var).pack(fill="x", pady=4)

    tk.Label(right_u, text="Mot de passe").pack(anchor="w")
    password_var = tk.StringVar()
    tk.Entry(right_u, textvariable=password_var, show="*").pack(fill="x", pady=4)

    def load_users():
        users_tree.delete(*users_tree.get_children())
        try:
            for row in get_users():
                users_tree.insert("", "end", values=row)
        except Exception as e:
            messagebox.showerror(
                "Erreur", f"Impossible de charger les utilisateurs : {e}"
            )

    def add_new_user():
        username = username_var.get().strip()
        password = password_var.get().strip()
        if not username or not password:
            messagebox.showwarning(
                "Erreur",
                "Nom d'utilisateur et mot de passe requis",
            )
            return
        try:
            uid = add_user(username, password)
            users_tree.insert("", "end", values=(uid, username))
            username_var.set("")
            password_var.set("")
            messagebox.showinfo("Succès", "Utilisateur ajouté")
        except Exception as e:
            messagebox.showerror("Erreur", f"Échec d'ajout : {e}")

    def delete_user_selected():
        sel = users_tree.selection()
        if not sel:
            messagebox.showwarning(
                "Erreur", "Sélectionnez un utilisateur à supprimer"
            )
            return
        uid = users_tree.item(sel[0])["values"][0]
        if messagebox.askyesno(
            "Confirmer", "Supprimer cet utilisateur ?"
        ):
            try:
                delete_user(uid)
                load_users()
                messagebox.showinfo("Succès", "Utilisateur supprimé")
            except Exception as e:
                messagebox.showerror(
                    "Erreur", f"Échec de la suppression : {e}"
                )

    btn_frame_u = tk.Frame(right_u)
    btn_frame_u.pack(fill="x", pady=8)
    add_user_btn = tk.Button(
        btn_frame_u,
        text="Ajouter",
        command=add_new_user,
        bg="#3498db",
        fg="white",
    )
    add_user_btn.pack(side=tk.LEFT, expand=True, fill="x", padx=2)

    del_user_btn = tk.Button(
        btn_frame_u,
        text="Supprimer",
        command=delete_user_selected,
        bg="#e74c3c",
        fg="white",
    )
    del_user_btn.pack(side=tk.LEFT, expand=True, fill="x", padx=2)

    load_users()

    # -----------------------------------------------------------------
    notebook.pack(fill=tk.BOTH, expand=True)

    # ---------- إرجاع القيم المطلوبة للـ Dashboard ----------
    # نعيد ثلاث كائنات: الـ Notebook نفسه، وشجرة المعاملات، وشجرة المستخدمين
    return notebook, users_tree
