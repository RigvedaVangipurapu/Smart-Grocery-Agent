"""
Memory Agent for Smart Grocery Memory Agent
==========================================
Handles purchase recording, retrieval, and expiry tracking using database operations.
"""

import os
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from database.schema import DatabaseManager


class MemoryAgent:
    """Agent responsible for managing purchase memory and expiry tracking."""
    
    def __init__(self, db_path: Optional[str] = None):
        """Initialize memory agent with database connection."""
        self.db_manager = DatabaseManager(db_path)
    
    def record_purchase(self, item: str, store: Optional[str] = None, 
                       date_purchased: Optional[datetime] = None, 
                       expiry_date: Optional[datetime] = None, 
                       notes: Optional[str] = None) -> Dict[str, Any]:
        """
        Record a new purchase in the database.
        
        Args:
            item: Name of the purchased item
            store: Store where item was purchased
            date_purchased: Date of purchase (defaults to now)
            expiry_date: Expiry date of the item
            notes: Additional notes about the purchase
            
        Returns:
            Dictionary with success status and message
        """
        try:
            if date_purchased is None:
                date_purchased = datetime.now()
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO purchases (item, store, date_purchased, expiry_date, notes)
                    VALUES (?, ?, ?, ?, ?)
                ''', (item, store, date_purchased, expiry_date, notes))
                
                conn.commit()
                
                purchase_id = cursor.lastrowid
                
                return {
                    'success': True,
                    'message': f"✅ Recorded purchase: {item} from {store or 'unknown store'} on {date_purchased.strftime('%Y-%m-%d')}",
                    'data': {
                        'purchase_id': purchase_id,
                        'item': item,
                        'store': store,
                        'date_purchased': date_purchased,
                        'expiry_date': expiry_date,
                        'notes': notes
                    }
                }
        except Exception as e:
            return {
                'success': False,
                'message': f"❌ Failed to record purchase: {str(e)}",
                'error': str(e)
            }
    
    def get_recent_purchases(self, days: int = 7, limit: int = 20) -> Dict[str, Any]:
        """
        Get recent purchases from the last N days.
        
        Args:
            days: Number of days to look back
            limit: Maximum number of purchases to return
            
        Returns:
            Dictionary with success status and purchase data
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT id, item, store, date_purchased, expiry_date, notes
                    FROM purchases
                    WHERE date_purchased >= ?
                    ORDER BY date_purchased DESC
                    LIMIT ?
                ''', (cutoff_date, limit))
                
                purchases = []
                for row in cursor.fetchall():
                    purchases.append({
                        'id': row[0],
                        'item': row[1],
                        'store': row[2],
                        'date_purchased': row[3],
                        'expiry_date': row[4],
                        'notes': row[5]
                    })
                
                if purchases:
                    message = f"📋 Recent purchases (last {days} days):\n\n"
                    for purchase in purchases:
                        message += f"• {purchase['item']}"
                        if purchase['store']:
                            message += f" from {purchase['store']}"
                        if purchase['date_purchased']:
                            date_str = purchase['date_purchased'].strftime('%Y-%m-%d')
                            message += f" on {date_str}"
                        if purchase['expiry_date']:
                            expiry_str = purchase['expiry_date'].strftime('%Y-%m-%d')
                            message += f" (expires {expiry_str})"
                        message += "\n"
                else:
                    message = f"No purchases found in the last {days} days."
                
                return {
                    'success': True,
                    'message': message,
                    'data': purchases
                }
        except Exception as e:
            return {
                'success': False,
                'message': f"❌ Failed to get recent purchases: {str(e)}",
                'error': str(e)
            }
    
    def get_purchases_by_store(self, store: str) -> Dict[str, Any]:
        """
        Get purchases from a specific store.
        
        Args:
            store: Name of the store
            
        Returns:
            Dictionary with success status and purchase data
        """
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT id, item, store, date_purchased, expiry_date, notes
                    FROM purchases
                    WHERE store LIKE ?
                    ORDER BY date_purchased DESC
                    LIMIT 10
                ''', (f'%{store}%',))
                
                purchases = []
                for row in cursor.fetchall():
                    purchases.append({
                        'id': row[0],
                        'item': row[1],
                        'store': row[2],
                        'date_purchased': row[3],
                        'expiry_date': row[4],
                        'notes': row[5]
                    })
                
                if purchases:
                    message = f"🏪 Recent purchases from {store}:\n\n"
                    for purchase in purchases:
                        message += f"• {purchase['item']}"
                        if purchase['date_purchased']:
                            date_str = purchase['date_purchased'].strftime('%Y-%m-%d')
                            message += f" on {date_str}"
                        if purchase['expiry_date']:
                            expiry_str = purchase['expiry_date'].strftime('%Y-%m-%d')
                            message += f" (expires {expiry_str})"
                        message += "\n"
                else:
                    message = f"No purchases found from {store}."
                
                return {
                    'success': True,
                    'message': message,
                    'data': purchases
                }
        except Exception as e:
            return {
                'success': False,
                'message': f"❌ Failed to get purchases from {store}: {str(e)}",
                'error': str(e)
            }
    
    def get_expiring_items(self, days_ahead: int = 7) -> Dict[str, Any]:
        """
        Get items that are expiring within the next N days.
        
        Args:
            days_ahead: Number of days ahead to check for expiry
            
        Returns:
            Dictionary with success status and expiring items data
        """
        try:
            future_date = datetime.now() + timedelta(days=days_ahead)
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT id, item, store, date_purchased, expiry_date, notes
                    FROM purchases
                    WHERE expiry_date IS NOT NULL 
                    AND expiry_date <= ?
                    AND expiry_date >= ?
                    ORDER BY expiry_date ASC
                ''', (future_date, datetime.now()))
                
                expiring_items = []
                for row in cursor.fetchall():
                    expiring_items.append({
                        'id': row[0],
                        'item': row[1],
                        'store': row[2],
                        'date_purchased': row[3],
                        'expiry_date': row[4],
                        'notes': row[5]
                    })
                
                if expiring_items:
                    message = f"⚠️ Items expiring in the next {days_ahead} days:\n\n"
                    for item in expiring_items:
                        days_until_expiry = (item['expiry_date'] - datetime.now()).days
                        message += f"• {item['item']}"
                        if item['store']:
                            message += f" from {item['store']}"
                        message += f" expires in {days_until_expiry} days ({item['expiry_date'].strftime('%Y-%m-%d')})"
                        message += "\n"
                else:
                    message = f"No items expiring in the next {days_ahead} days."
                
                return {
                    'success': True,
                    'message': message,
                    'data': expiring_items
                }
        except Exception as e:
            return {
                'success': False,
                'message': f"❌ Failed to get expiring items: {str(e)}",
                'error': str(e)
            }
    
    def search_purchases(self, query: str, limit: int = 10) -> Dict[str, Any]:
        """
        Search purchases by item name or notes.
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            Dictionary with success status and search results
        """
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT id, item, store, date_purchased, expiry_date, notes
                    FROM purchases
                    WHERE item LIKE ? OR notes LIKE ?
                    ORDER BY date_purchased DESC
                    LIMIT ?
                ''', (f'%{query}%', f'%{query}%', limit))
                
                results = []
                for row in cursor.fetchall():
                    results.append({
                        'id': row[0],
                        'item': row[1],
                        'store': row[2],
                        'date_purchased': row[3],
                        'expiry_date': row[4],
                        'notes': row[5]
                    })
                
                if results:
                    message = f"🔍 Search results for '{query}':\n\n"
                    for result in results:
                        message += f"• {result['item']}"
                        if result['store']:
                            message += f" from {result['store']}"
                        if result['date_purchased']:
                            date_str = result['date_purchased'].strftime('%Y-%m-%d')
                            message += f" on {date_str}"
                        if result['expiry_date']:
                            expiry_str = result['expiry_date'].strftime('%Y-%m-%d')
                            message += f" (expires {expiry_str})"
                        message += "\n"
                else:
                    message = f"No purchases found matching '{query}'."
                
                return {
                    'success': True,
                    'message': message,
                    'data': results
                }
        except Exception as e:
            return {
                'success': False,
                'message': f"❌ Failed to search purchases: {str(e)}",
                'error': str(e)
            }
    
    def get_purchase_statistics(self) -> Dict[str, Any]:
        """
        Get purchase statistics and insights.
        
        Returns:
            Dictionary with success status and statistics
        """
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Total purchases
                cursor.execute('SELECT COUNT(*) FROM purchases')
                total_purchases = cursor.fetchone()[0]
                
                # Most frequent items
                cursor.execute('''
                    SELECT item, COUNT(*) as count
                    FROM purchases
                    GROUP BY item
                    ORDER BY count DESC
                    LIMIT 5
                ''')
                frequent_items = cursor.fetchall()
                
                # Most frequent stores
                cursor.execute('''
                    SELECT store, COUNT(*) as count
                    FROM purchases
                    WHERE store IS NOT NULL
                    GROUP BY store
                    ORDER BY count DESC
                    LIMIT 5
                ''')
                frequent_stores = cursor.fetchall()
                
                # Recent activity (last 30 days)
                thirty_days_ago = datetime.now() - timedelta(days=30)
                cursor.execute('''
                    SELECT COUNT(*) FROM purchases
                    WHERE date_purchased >= ?
                ''', (thirty_days_ago,))
                recent_purchases = cursor.fetchone()[0]
                
                stats = {
                    'total_purchases': total_purchases,
                    'recent_purchases_30_days': recent_purchases,
                    'frequent_items': [{'item': item, 'count': count} for item, count in frequent_items],
                    'frequent_stores': [{'store': store, 'count': count} for store, count in frequent_stores]
                }
                
                message = f"📊 Purchase Statistics:\n\n"
                message += f"• Total purchases: {total_purchases}\n"
                message += f"• Recent purchases (30 days): {recent_purchases}\n\n"
                
                if frequent_items:
                    message += "Most frequent items:\n"
                    for item_data in frequent_items:
                        message += f"• {item_data[0]} ({item_data[1]} times)\n"
                    message += "\n"
                
                if frequent_stores:
                    message += "Most frequent stores:\n"
                    for store_data in frequent_stores:
                        message += f"• {store_data[0]} ({store_data[1]} times)\n"
                
                return {
                    'success': True,
                    'message': message,
                    'data': stats
                }
        except Exception as e:
            return {
                'success': False,
                'message': f"❌ Failed to get statistics: {str(e)}",
                'error': str(e)
            }
