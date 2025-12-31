from database.db import get_connection


# ============ Fonctions de gestion des mouvements de stock (mis à jour) ============

def add_stock_movement(product_id, quantity, price, partner_id=None, movement_type="Achat", partner_type=None):
    """
    Ajouter un nouveau mouvement de stock
    - movement_type: 'Achat' ou 'Vente'
    - partner_type: 'supplier' ou 'customer'
    """
    conn = get_connection()
    c = conn.cursor()
    
    # Déterminer le type de partenaire si non fourni
    if partner_type is None:
        partner_type = "supplier" if movement_type == "Achat" else "customer"
    
    # Ajouter le mouvement
    c.execute("""
        INSERT INTO stock_movements 
        (product_id, quantity, movement_type, price, partner_id, partner_type) 
        VALUES (?, ?, ?, ?, ?, ?)
    """, (product_id, quantity, movement_type, price, partner_id, partner_type))
    
    # Mettre à jour la quantité du produit
    c.execute("UPDATE products SET qty = qty + ? WHERE id = ?", (quantity, product_id))
    
    conn.commit()
    last_id = c.lastrowid
    conn.close()
    return last_id

def get_stock_movements():
    """Obtenir tous les mouvements de stock"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT 
            sm.id,
            p.name as product_name,
            sm.quantity,
            sm.movement_type,
            sm.price,
            sm.date,
            CASE 
                WHEN sm.partner_type = 'supplier' THEN s.name
                WHEN sm.partner_type = 'customer' THEN c.name
                ELSE 'N/A'
            END as partner_name,
            sm.partner_type
        FROM stock_movements sm
        JOIN products p ON sm.product_id = p.id
        LEFT JOIN suppliers s ON sm.partner_type = 'supplier' AND sm.partner_id = s.id
        LEFT JOIN customers c ON sm.partner_type = 'customer' AND sm.partner_id = c.id
        ORDER BY sm.date DESC, sm.id DESC
    """)
    rows = c.fetchall()
    conn.close()
    return rows

def get_stock_movements_by_product(product_id):
    """Obtenir les mouvements de stock pour un produit donné"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT 
            sm.id,
            sm.quantity,
            sm.movement_type,
            sm.price,
            sm.date,
            CASE 
                WHEN sm.partner_type = 'supplier' THEN s.name
                WHEN sm.partner_type = 'customer' THEN c.name
                ELSE 'N/A'
            END as partner_name
        FROM stock_movements sm
        LEFT JOIN suppliers s ON sm.partner_type = 'supplier' AND sm.partner_id = s.id
        LEFT JOIN customers c ON sm.partner_type = 'customer' AND sm.partner_id = c.id
        WHERE sm.product_id = ?
        ORDER BY sm.date DESC
    """, (product_id,))
    rows = c.fetchall()
    conn.close()
    return rows

def update_product_quantity(product_id, quantity_change):
    """Mettre à jour la quantité du produit"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE products SET qty = qty + ? WHERE id = ?", (quantity_change, product_id))
    conn.commit()
    conn.close()

def delete_stock_movement(movement_id):
    """Supprimer un mouvement de stock et restaurer la quantité"""
    conn = get_connection()
    c = conn.cursor()
    
    # Récupérer d'abord les informations du mouvement
    c.execute("SELECT product_id, quantity FROM stock_movements WHERE id = ?", (movement_id,))
    movement = c.fetchone()
    
    if movement:
        product_id, quantity = movement
        
        # Supprimer le mouvement
        c.execute("DELETE FROM stock_movements WHERE id = ?", (movement_id,))
        
        # Restaurer la quantité
        c.execute("UPDATE products SET qty = qty - ? WHERE id = ?", (quantity, product_id))
        
        conn.commit()
        conn.close()
        return True
    
    conn.close()
    return False



# ============ Fonctions de statistiques et rapports ============
def get_inventory_summary():
    """Obtenir le résumé de l'inventaire"""
    conn = get_connection()
    c = conn.cursor()
    
    c.execute("""
        SELECT 
            COUNT(*) as total_movements,
            SUM(CASE WHEN movement_type = 'Achat' THEN quantity ELSE 0 END) as total_purchases,
            SUM(CASE WHEN movement_type = 'Vente' THEN ABS(quantity) ELSE 0 END) as total_sales,
            SUM(CASE WHEN movement_type = 'Achat' THEN quantity * price ELSE 0 END) as total_purchase_value,
            SUM(CASE WHEN movement_type = 'Vente' THEN ABS(quantity) * price ELSE 0 END) as total_sales_value
        FROM stock_movements
    """)
    summary = c.fetchone()
    
    # Produits en faible stock (utilise qty_min si défini, sinon fallback sur paramètre global)
    try:
        threshold_param = get_parameter_by_key('low_stock_threshold')
        global_threshold = int(threshold_param) if threshold_param is not None else 10
    except Exception:
        global_threshold = 10

    c.execute("SELECT qty, qty_min FROM products")
    low_count = 0
    for qty_val, qty_min_val in c.fetchall():
        effective = qty_min_val if qty_min_val is not None else global_threshold
        if qty_val < effective:
            low_count += 1
    low_stock = low_count

    # Valeur totale de l'inventaire (basée sur le prix d'achat)
    c.execute("SELECT SUM(price_purchase * qty) FROM products")
    inventory_value = c.fetchone()[0]
    
    conn.close()
    
    return {
        'total_movements': summary[0] or 0,
        'total_purchases': summary[1] or 0,
        'total_sales': summary[2] or 0,
        'total_purchase_value': summary[3] or 0,
        'total_sales_value': summary[4] or 0,
        'low_stock_count': low_stock or 0,
        'inventory_value': inventory_value or 0
    }

# ============ Fonctions de gestion des paramètres ============
def get_parameter_by_key(param_key):
    """Obtenir un paramètre par clé"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT param_value FROM parameters WHERE param_key = ?", (param_key,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else None
