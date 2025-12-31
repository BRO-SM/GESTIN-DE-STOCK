from database.db import get_connection

# ============ Fonctions de paramètres ============

def add_parameter(param_key, param_value):
    """Ajouter un nouveau paramètre"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO parameters (param_key, param_value) VALUES (?, ?)", 
              (param_key, param_value))
    conn.commit()
    last_id = c.lastrowid
    conn.close()
    return last_id

def get_parameters():
    """Obtenir tous les paramètres"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, param_key, param_value FROM parameters ORDER BY id")
    rows = c.fetchall()
    conn.close()
    return rows

def get_parameter_by_key(param_key):
    """Obtenir un paramètre par clé"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT param_value FROM parameters WHERE param_key = ?", (param_key,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else None

def update_parameter(param_id, param_key, param_value):
    """Mettre à jour un paramètre"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE parameters SET param_key = ?, param_value = ? WHERE id = ?", 
              (param_key, param_value, param_id))
    conn.commit()
    conn.close()

def delete_parameter(param_id):
    """Supprimer un paramètre"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM parameters WHERE id = ?", (param_id,))
    conn.commit()
    conn.close()


