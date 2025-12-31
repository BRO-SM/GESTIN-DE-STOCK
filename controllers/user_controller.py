from database.db import get_connection


    # ============ Fonctions de gestion des utilisateurs ============

def get_users():
    """Obtenir tous les utilisateurs"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, username FROM users ORDER BY id")
    rows = c.fetchall()
    conn.close()
    return rows

def add_user(username, password):
    """Ajouter un nouvel utilisateur"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE username = ?", (username,))
    if c.fetchone():
        conn.close()
        raise ValueError("Le nom d'utilisateur existe déjà")
    c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
    conn.commit()
    last_id = c.lastrowid
    conn.close()
    return last_id

def verify_user(username, password):
    """Vérifier les informations d'identification de l'utilisateur"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE username = ? AND password = ?", (username, password))
    user = c.fetchone()
    conn.close()
    return user[0] if user else None

def delete_user(user_id):
    """Supprimer un utilisateur"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()

