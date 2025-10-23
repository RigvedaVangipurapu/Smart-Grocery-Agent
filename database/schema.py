"""
Database Schema for Smart Grocery Memory Agent
=============================================
Defines the SQLite database structure for purchases and shopping list.
"""

import sqlite3
import os
from datetime import datetime
from pathlib import Path


class DatabaseManager:
    """Manages SQLite database operations for the grocery agent."""
    
    def __init__(self, db_path: str = None):
        """Initialize database manager.
        
        Args:
            db_path: Path to SQLite database file
        """
        if db_path is None:
            db_path = os.getenv('DATABASE_PATH', './database/grocery_agent.db')
        
        # Ensure database directory exists
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get database connection."""
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Initialize database with required tables."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Create purchases table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS purchases (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item TEXT NOT NULL,
                    store TEXT,
                    date_purchased DATETIME DEFAULT CURRENT_TIMESTAMP,
                    expiry_date DATETIME,
                    notes TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create shopping_list table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS shopping_list (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item TEXT NOT NULL,
                    status TEXT DEFAULT 'pending',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create indexes for better performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_purchases_item ON purchases(item)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_purchases_store ON purchases(store)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_purchases_date ON purchases(date_purchased)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_shopping_list_item ON shopping_list(item)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_shopping_list_status ON shopping_list(status)')
            
            conn.commit()
    
    def test_connection(self):
        """Test database connection and return True if successful."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                return True
        except Exception as e:
            print(f"Database connection failed: {e}")
            return False


def create_sample_data():
    """Create sample data for testing."""
    db = DatabaseManager()
    
    with db.get_connection() as conn:
        cursor = conn.cursor()
        
        # Sample purchases
        sample_purchases = [
            ('milk', 'Target', '2024-01-15 10:30:00', '2024-01-22 10:30:00', 'expires in a week'),
            ('eggs', 'Target', '2024-01-15 10:30:00', '2024-01-25 10:30:00', 'expires in 10 days'),
            ('bread', 'Whole Foods', '2024-01-14 15:45:00', '2024-01-21 15:45:00', 'expires in a week'),
            ('apples', 'Whole Foods', '2024-01-14 15:45:00', None, None),
        ]
        
        cursor.executemany('''
            INSERT INTO purchases (item, store, date_purchased, expiry_date, notes)
            VALUES (?, ?, ?, ?, ?)
        ''', sample_purchases)
        
        # Sample shopping list
        sample_list = [
            ('coffee beans', 'pending'),
            ('honey', 'pending'),
            ('yogurt', 'pending'),
        ]
        
        cursor.executemany('''
            INSERT INTO shopping_list (item, status)
            VALUES (?, ?)
        ''', sample_list)
        
        conn.commit()
        print("✅ Sample data created successfully!")


if __name__ == "__main__":
    # Test database setup
    print("Setting up database...")
    db = DatabaseManager()
    
    if db.test_connection():
        print("✅ Database connection successful!")
        create_sample_data()
    else:
        print("❌ Database connection failed!")
