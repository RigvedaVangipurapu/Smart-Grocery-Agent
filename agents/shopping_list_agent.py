"""
Shopping List Agent for Smart Grocery Memory Agent
=================================================
Handles shopping list management including adding, removing, and displaying items.
"""

import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from database.schema import DatabaseManager


class ShoppingListAgent:
    """Agent responsible for managing the shopping list."""
    
    def __init__(self, db_path: Optional[str] = None):
        """Initialize shopping list agent with database connection."""
        self.db_manager = DatabaseManager(db_path)
    
    def add_item(self, item: str, notes: Optional[str] = None) -> Dict[str, Any]:
        """
        Add an item to the shopping list.
        
        Args:
            item: Name of the item to add
            notes: Optional notes about the item
            
        Returns:
            Dictionary with success status and message
        """
        try:
            # Check if item already exists
            existing_item = self._get_item_by_name(item)
            if existing_item:
                if existing_item['status'] == 'pending':
                    return {
                        'success': False,
                        'message': f"⚠️ '{item}' is already on your shopping list.",
                        'data': existing_item
                    }
                else:
                    # Update existing completed item to pending
                    return self._update_item_status(existing_item['id'], 'pending')
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO shopping_list (item, status, notes)
                    VALUES (?, 'pending', ?)
                ''', (item, notes))
                
                conn.commit()
                
                item_id = cursor.lastrowid
                
                return {
                    'success': True,
                    'message': f"✅ Added '{item}' to your shopping list!",
                    'data': {
                        'id': item_id,
                        'item': item,
                        'status': 'pending',
                        'notes': notes,
                        'created_at': datetime.now()
                    }
                }
        except Exception as e:
            return {
                'success': False,
                'message': f"❌ Failed to add '{item}' to your list: {str(e)}",
                'error': str(e)
            }
    
    def remove_item(self, item: str) -> Dict[str, Any]:
        """
        Remove an item from the shopping list.
        
        Args:
            item: Name of the item to remove
            
        Returns:
            Dictionary with success status and message
        """
        try:
            # Find the item
            existing_item = self._get_item_by_name(item)
            if not existing_item:
                return {
                    'success': False,
                    'message': f"⚠️ '{item}' is not on your shopping list.",
                    'data': None
                }
            
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    DELETE FROM shopping_list
                    WHERE id = ?
                ''', (existing_item['id'],))
                
                conn.commit()
                
                return {
                    'success': True,
                    'message': f"✅ Removed '{item}' from your shopping list!",
                    'data': existing_item
                }
        except Exception as e:
            return {
                'success': False,
                'message': f"❌ Failed to remove '{item}' from your list: {str(e)}",
                'error': str(e)
            }
    
    def show_list(self, status: Optional[str] = None) -> Dict[str, Any]:
        """
        Show the shopping list.
        
        Args:
            status: Filter by status ('pending', 'bought', or None for all)
            
        Returns:
            Dictionary with success status and list data
        """
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                if status:
                    cursor.execute('''
                        SELECT id, item, status, notes, created_at, updated_at
                        FROM shopping_list
                        WHERE status = ?
                        ORDER BY created_at ASC
                    ''', (status,))
                else:
                    cursor.execute('''
                        SELECT id, item, status, notes, created_at, updated_at
                        FROM shopping_list
                        ORDER BY status ASC, created_at ASC
                    ''')
                
                items = []
                for row in cursor.fetchall():
                    items.append({
                        'id': row[0],
                        'item': row[1],
                        'status': row[2],
                        'notes': row[3],
                        'created_at': row[4],
                        'updated_at': row[5]
                    })
                
                if items:
                    message = "🛒 Your Shopping List:\n\n"
                    
                    # Group by status
                    pending_items = [item for item in items if item['status'] == 'pending']
                    bought_items = [item for item in items if item['status'] == 'bought']
                    
                    if pending_items:
                        message += "**To Buy:**\n"
                        for item in pending_items:
                            message += f"• {item['item']}"
                            if item['notes']:
                                message += f" ({item['notes']})"
                            message += "\n"
                        message += "\n"
                    
                    if bought_items:
                        message += "**Bought:**\n"
                        for item in bought_items:
                            message += f"• {item['item']}"
                            if item['notes']:
                                message += f" ({item['notes']})"
                            message += "\n"
                else:
                    message = "Your shopping list is empty! Add some items to get started."
                
                return {
                    'success': True,
                    'message': message,
                    'data': items
                }
        except Exception as e:
            return {
                'success': False,
                'message': f"❌ Failed to show shopping list: {str(e)}",
                'error': str(e)
            }
    
    def mark_as_bought(self, item: str) -> Dict[str, Any]:
        """
        Mark an item as bought.
        
        Args:
            item: Name of the item to mark as bought
            
        Returns:
            Dictionary with success status and message
        """
        try:
            existing_item = self._get_item_by_name(item)
            if not existing_item:
                return {
                    'success': False,
                    'message': f"⚠️ '{item}' is not on your shopping list.",
                    'data': None
                }
            
            if existing_item['status'] == 'bought':
                return {
                    'success': False,
                    'message': f"⚠️ '{item}' is already marked as bought.",
                    'data': existing_item
                }
            
            return self._update_item_status(existing_item['id'], 'bought')
        except Exception as e:
            return {
                'success': False,
                'message': f"❌ Failed to mark '{item}' as bought: {str(e)}",
                'error': str(e)
            }
    
    def mark_as_pending(self, item: str) -> Dict[str, Any]:
        """
        Mark an item as pending (not bought yet).
        
        Args:
            item: Name of the item to mark as pending
            
        Returns:
            Dictionary with success status and message
        """
        try:
            existing_item = self._get_item_by_name(item)
            if not existing_item:
                return {
                    'success': False,
                    'message': f"⚠️ '{item}' is not on your shopping list.",
                    'data': None
                }
            
            if existing_item['status'] == 'pending':
                return {
                    'success': False,
                    'message': f"⚠️ '{item}' is already marked as pending.",
                    'data': existing_item
                }
            
            return self._update_item_status(existing_item['id'], 'pending')
        except Exception as e:
            return {
                'success': False,
                'message': f"❌ Failed to mark '{item}' as pending: {str(e)}",
                'error': str(e)
            }
    
    def clear_completed(self) -> Dict[str, Any]:
        """
        Remove all completed (bought) items from the list.
        
        Returns:
            Dictionary with success status and message
        """
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    DELETE FROM shopping_list
                    WHERE status = 'bought'
                ''')
                
                deleted_count = cursor.rowcount
                conn.commit()
                
                return {
                    'success': True,
                    'message': f"✅ Removed {deleted_count} completed item(s) from your list!",
                    'data': {'deleted_count': deleted_count}
                }
        except Exception as e:
            return {
                'success': False,
                'message': f"❌ Failed to clear completed items: {str(e)}",
                'error': str(e)
            }
    
    def get_list_statistics(self) -> Dict[str, Any]:
        """
        Get shopping list statistics.
        
        Returns:
            Dictionary with success status and statistics
        """
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Total items
                cursor.execute('SELECT COUNT(*) FROM shopping_list')
                total_items = cursor.fetchone()[0]
                
                # Pending items
                cursor.execute('SELECT COUNT(*) FROM shopping_list WHERE status = "pending"')
                pending_items = cursor.fetchone()[0]
                
                # Bought items
                cursor.execute('SELECT COUNT(*) FROM shopping_list WHERE status = "bought"')
                bought_items = cursor.fetchone()[0]
                
                # Recent additions (last 7 days)
                from datetime import timedelta
                week_ago = datetime.now() - timedelta(days=7)
                cursor.execute('''
                    SELECT COUNT(*) FROM shopping_list
                    WHERE created_at >= ?
                ''', (week_ago,))
                recent_additions = cursor.fetchone()[0]
                
                stats = {
                    'total_items': total_items,
                    'pending_items': pending_items,
                    'bought_items': bought_items,
                    'recent_additions': recent_additions
                }
                
                message = f"📊 Shopping List Statistics:\n\n"
                message += f"• Total items: {total_items}\n"
                message += f"• Pending: {pending_items}\n"
                message += f"• Bought: {bought_items}\n"
                message += f"• Added this week: {recent_additions}\n"
                
                return {
                    'success': True,
                    'message': message,
                    'data': stats
                }
        except Exception as e:
            return {
                'success': False,
                'message': f"❌ Failed to get list statistics: {str(e)}",
                'error': str(e)
            }
    
    def _get_item_by_name(self, item: str) -> Optional[Dict[str, Any]]:
        """Get an item from the shopping list by name."""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT id, item, status, notes, created_at, updated_at
                    FROM shopping_list
                    WHERE LOWER(item) = LOWER(?)
                    ORDER BY created_at DESC
                    LIMIT 1
                ''', (item,))
                
                row = cursor.fetchone()
                if row:
                    return {
                        'id': row[0],
                        'item': row[1],
                        'status': row[2],
                        'notes': row[3],
                        'created_at': row[4],
                        'updated_at': row[5]
                    }
                return None
        except Exception as e:
            return None
    
    def _update_item_status(self, item_id: int, status: str) -> Dict[str, Any]:
        """Update the status of an item in the shopping list."""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    UPDATE shopping_list
                    SET status = ?, updated_at = ?
                    WHERE id = ?
                ''', (status, datetime.now(), item_id))
                
                conn.commit()
                
                # Get updated item
                cursor.execute('''
                    SELECT id, item, status, notes, created_at, updated_at
                    FROM shopping_list
                    WHERE id = ?
                ''', (item_id,))
                
                row = cursor.fetchone()
                updated_item = {
                    'id': row[0],
                    'item': row[1],
                    'status': row[2],
                    'notes': row[3],
                    'created_at': row[4],
                    'updated_at': row[5]
                }
                
                status_text = "bought" if status == "bought" else "pending"
                return {
                    'success': True,
                    'message': f"✅ Marked '{updated_item['item']}' as {status_text}!",
                    'data': updated_item
                }
        except Exception as e:
            return {
                'success': False,
                'message': f"❌ Failed to update item status: {str(e)}",
                'error': str(e)
            }
