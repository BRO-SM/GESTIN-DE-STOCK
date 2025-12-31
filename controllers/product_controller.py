from database.db import get_connection


# ============ Fonctions de gestion des produits ============

def add_products(name, price_sale, qty=0, price_purchase=None, qty_min=None):
    """Ajouter un nouveau produit (prix de vente, prix d'achat et seuil min de stock). Si price_purchase est None, il prendra la valeur de price_sale."""
    conn = get_connection()
    c = conn.cursor()
    if price_purchase is None:
        price_purchase = price_sale
    c.execute("INSERT INTO products (name, price_sale, price_purchase, qty, qty_min) VALUES (?, ?, ?, ?, ?)", (name, price_sale, price_purchase, qty, qty_min))
    conn.commit()
    last_id = c.lastrowid
    conn.close()
    return last_id

def get_products():
    """Obtenir tous les produits"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, name, price_sale, price_purchase, qty, qty_min FROM products ORDER BY id")
    rows = c.fetchall()
    conn.close()
    return rows

def get_product_by_id(product_id):
    """Obtenir un produit par son identifiant"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, name, price_sale, price_purchase, qty, qty_min FROM products WHERE id = ?", (product_id,))
    row = c.fetchone()
    conn.close()
    return row

def update_product(product_id, name=None, price_sale=None, price_purchase=None, qty=None, qty_min=None):
    """Mettre à jour les données du produit"""
    conn = get_connection()
    c = conn.cursor()
    
    updates = []
    params = []
    
    if name is not None:
        updates.append("name = ?")
        params.append(name)
    if price_sale is not None:
        updates.append("price_sale = ?")
        params.append(price_sale)
    if price_purchase is not None:
        updates.append("price_purchase = ?")
        params.append(price_purchase)
    if qty is not None:
        updates.append("qty = ?")
        params.append(qty)
    if qty_min is not None:
        updates.append("qty_min = ?")
        params.append(qty_min)
    
    if updates:
        params.append(product_id)
        query = f"UPDATE products SET {', '.join(updates)} WHERE id = ?"
        c.execute(query, params)
        conn.commit()
    
    conn.close()

def delete_product(product_id):
    """Supprimer un produit"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()

def search_products(keyword):
    """Rechercher des produits"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, name, price_sale, price_purchase, qty, qty_min FROM products WHERE name LIKE ? ORDER BY name", 
              (f"%{keyword}%",))
    rows = c.fetchall()
    conn.close()
    return rows


# ============ Fonctions de statistiques et rapports ============


def get_low_stock_products(threshold=None):
    """Obtenir les produits en faible stock. Si threshold est None utilise le paramètre global 'low_stock_threshold'."""
    conn = get_connection()
    c = conn.cursor()

    try:
        if threshold is None:
            threshold_param = get_parameter_by_key('low_stock_threshold')
            threshold = int(threshold_param) if threshold_param is not None else 10
    except Exception:
        threshold = 10

    c.execute("SELECT id, name, price_sale, price_purchase, qty, qty_min FROM products ORDER BY qty ASC")
    rows = []
    for row in c.fetchall():
        pid, name, price_sale, price_purchase, qty, qty_min = row
        effective = qty_min if qty_min is not None else threshold
        if qty <= effective:
            rows.append((pid, name, price_sale, price_purchase, qty, qty_min))

    conn.close()
    return rows


# ============ Fonctions de gestion des paramètres ============
def get_parameter_by_key(param_key):
    """Obtenir un paramètre par clé"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT param_value FROM parameters WHERE param_key = ?", (param_key,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else None
