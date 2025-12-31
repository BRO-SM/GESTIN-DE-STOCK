from database.db import get_connection

# ============ Fonctions de gestion des fournisseurs ============

def add_supplier(name, email, phone):
    """Ajouter un nouveau fournisseur"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO suppliers (name, email, phone) VALUES (?, ?, ?)", (name, email, phone))
    conn.commit()
    last_id = c.lastrowid
    conn.close()
    return last_id

def get_suppliers():
    """Obtenir tous les fournisseurs"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, name, email, phone FROM suppliers ORDER BY id")
    rows = c.fetchall()
    conn.close()
    return rows

def get_supplier_by_id(supplier_id):
    """Obtenir un fournisseur par son identifiant"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, name, email, phone FROM suppliers WHERE id = ?", (supplier_id,))
    row = c.fetchone()
    conn.close()
    return row


def update_supplier(supplier_id, name=None, email=None, phone=None):
    """Mettre à jour les données du fournisseur"""
    conn = get_connection()
    c = conn.cursor()
    updates = []
    params = []
    if name is not None:
        updates.append("name = ?")
        params.append(name)
    if email is not None:
        updates.append("email = ?")
        params.append(email)
    if phone is not None:
        updates.append("phone = ?")
        params.append(phone)
    if updates:
        params.append(supplier_id)
        query = f"UPDATE suppliers SET {', '.join(updates)} WHERE id = ?"
        c.execute(query, params)
        conn.commit()
    conn.close()


def delete_supplier(supplier_id):
    """Supprimer un fournisseur"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM suppliers WHERE id = ?", (supplier_id,))
    conn.commit()
    conn.close()


def search_suppliers(keyword):
    """Recherche de fournisseurs par nom"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, name, email, phone FROM suppliers WHERE name LIKE ? ORDER BY name", (f"%{keyword}%",))
    rows = c.fetchall()
    conn.close()
    return rows
