import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), 'data.db')

def get_connection():
    """Obtenir une connexion à la base de données"""
    return sqlite3.connect(DB_PATH)

def init_db():
    """Initialiser la base de données avec toutes les tables"""
    conn = get_connection()
    # Activer les contraintes foreign key pour la session
    conn.execute("PRAGMA foreign_keys = ON")
    c = conn.cursor()
    
    # Table des utilisateurs
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE,
        password TEXT
    )
    """)
    
    # Table des produits
    c.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name TEXT,
        price_sale REAL DEFAULT 0,
        price_purchase REAL DEFAULT 0,
        qty INTEGER DEFAULT 0,
        qty_min INTEGER DEFAULT NULL,
        date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Table des fournisseurs
    c.execute("""
    CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT,
        phone TEXT
    )
    """)
    
    # Table des clients
    c.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT,
        phone TEXT
    )
    """)
    
    # Table des mouvements de stock (mis à jour)
    c.execute("""
    CREATE TABLE IF NOT EXISTS stock_movements (
        id INTEGER PRIMARY KEY,
        product_id INTEGER,
        quantity INTEGER,
        movement_type TEXT DEFAULT 'Achat',  -- 'Achat' ou 'Vente'
        price REAL,
        date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        partner_id INTEGER,  -- peut être supplier_id ou customer_id
        partner_type TEXT,   -- 'supplier' ou 'customer'
        FOREIGN KEY (product_id) REFERENCES products(id)
    )
    """)

    # Migration: ensure older DBs have required columns
    c.execute("PRAGMA table_info(stock_movements)")
    existing_cols = [row[1] for row in c.fetchall()]
    if 'movement_type' not in existing_cols:
        c.execute("ALTER TABLE stock_movements ADD COLUMN movement_type TEXT DEFAULT 'Achat'")
    if 'partner_id' not in existing_cols:
        c.execute("ALTER TABLE stock_movements ADD COLUMN partner_id INTEGER")
    if 'partner_type' not in existing_cols:
        c.execute("ALTER TABLE stock_movements ADD COLUMN partner_type TEXT")

    # Migration: s'assurer que la table products dispose des colonnes price_sale et price_purchase
    c.execute("PRAGMA table_info(products)")
    prod_cols = [row[1] for row in c.fetchall()]
    if 'price_sale' not in prod_cols:
        c.execute("ALTER TABLE products ADD COLUMN price_sale REAL DEFAULT 0")
    if 'price_purchase' not in prod_cols:
        c.execute("ALTER TABLE products ADD COLUMN price_purchase REAL DEFAULT 0")
    # Add qty_min column if missing
    if 'qty_min' not in prod_cols:
        c.execute("ALTER TABLE products ADD COLUMN qty_min INTEGER DEFAULT NULL")
    if 'price' in prod_cols:
        # Migrer l'ancienne colonne 'price' vers price_sale / price_purchase si nécessaire
        c.execute("UPDATE products SET price_sale = price WHERE price_sale IS NULL OR price_sale = 0")
        c.execute("UPDATE products SET price_purchase = price WHERE price_purchase IS NULL OR price_purchase = 0")
    # Table des paramètres
    c.execute("""
    CREATE TABLE IF NOT EXISTS parameters (
        id INTEGER PRIMARY KEY,
        param_key TEXT UNIQUE,
        param_value TEXT
    )
    """)

    # Supprimer d'anciens flags d'export qui ne sont plus utilisés
    try:
        c.execute("DELETE FROM parameters WHERE param_key IN ('export_invoice_pdf','export_invoice_excel')")
    except Exception:
        pass
    
    # Ajouter l'utilisateur administrateur par défaut
    c.execute("INSERT OR IGNORE INTO users (id, username, password) VALUES (1, ?, ?)", ('admin', 'admin1'))

    # Indexes utiles
    try:
        c.execute("CREATE INDEX IF NOT EXISTS idx_stock_movements_product ON stock_movements(product_id)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_stock_movements_date ON stock_movements(date)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_products_name ON products(name)")
    except Exception:
        pass

    conn.commit()
    conn.close()
    print("Base de données initialisée avec succès!")








# ============ Fonctions de sauvegarde ============

def backup_database():
    """Créer une sauvegarde de la base de données"""
    if not os.path.exists('backups'):
        os.makedirs('backups')
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = f'backups/data_backup_{timestamp}.db'
    
    # Copier le fichier
    import shutil
    shutil.copy2(DB_PATH, backup_path)
    
    return backup_path

def restore_database(backup_path):
    """Restaurer la base de données à partir d'une sauvegarde"""
    if os.path.exists(backup_path):
        import shutil
        shutil.copy2(backup_path, DB_PATH)
        return True
    return False

# ============ Fonctions d'initialisation ============

def setup_default_data():
    """Initialiser les données par défaut"""
    conn = get_connection()
    c = conn.cursor()
    
    # Paramètres par défaut
    default_params = [
        ('company_name', 'Mon Entreprise'),
        ('currency', 'MAD'),
        ('low_stock_threshold', '10'),
        ('tax_rate', '20'),
        ('language', 'fr')
    ]
    
    for key, value in default_params:
        c.execute("INSERT OR IGNORE INTO parameters (param_key, param_value) VALUES (?, ?)", 
                 (key, value))
    
    conn.commit()
    conn.close()

def initialize_system():
    """Initialiser le système entièrement"""
    init_db()
    setup_default_data()
    print("Système initialisé avec succès!")
