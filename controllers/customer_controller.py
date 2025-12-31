from database.db import get_connection

# ============ Fonctions de gestion des clients ============

def add_customer(name, email, phone):
    """Ajouter un nouveau client"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO customers (name, email, phone) VALUES (?, ?, ?)", (name, email, phone))
    conn.commit()
    last_id = c.lastrowid
    conn.close()
    return last_id

def get_customers():
    """Obtenir tous les clients"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, name, email, phone FROM customers ORDER BY id")
    rows = c.fetchall()
    conn.close()
    return rows

def get_customer_by_id(customer_id):
    """Obtenir un client par son identifiant"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, name, email, phone FROM customers WHERE id = ?", (customer_id,))
    row = c.fetchone()
    conn.close()
    return row


def update_customer(customer_id, name=None, email=None, phone=None):
    """Mettre à jour les données du client"""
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
        params.append(customer_id)
        query = f"UPDATE customers SET {', '.join(updates)} WHERE id = ?"
        c.execute(query, params)
        conn.commit()
    conn.close()


def delete_customer(customer_id):
    """Supprimer un client"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
    conn.commit()
    conn.close()


def search_customers(keyword):
    """Recherche de clients par nom"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, name, email, phone FROM customers WHERE name LIKE ? ORDER BY name", (f"%{keyword}%",))
    rows = c.fetchall()
    conn.close()
    return rows
