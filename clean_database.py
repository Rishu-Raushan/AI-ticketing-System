#!/usr/bin/env python3
"""
Database Cleanup Script
Deletes all data except admin users from the AI Ticket System database.

This script will:
1. Delete all tickets
2. Delete all comments
3. Delete all notifications  
4. Delete all attachments
5. Delete all non-admin users (keeping only users with is_admin=True)
"""

import sys
import os
from bson import ObjectId

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.core.database import db

def clean_database():
    """Clean the database, keeping only admin users."""
    try:
        print("🔍 Starting database cleanup...")
        print("=" * 50)
        
        # 1. Check current state
        print("\n📊 Current database state:")
        users_count = db["users"].count_documents({})
        admin_count = db["users"].count_documents({"is_admin": True})
        tickets_count = db["tickets"].count_documents({})
        comments_count = db["comments"].count_documents({})
        notifications_count = db["notifications"].count_documents({})
        attachments_count = db["attachments"].count_documents({})
        
        print(f"   Users: {users_count} (Admins: {admin_count})")
        print(f"   Tickets: {tickets_count}")
        print(f"   Comments: {comments_count}")
        print(f"   Notifications: {notifications_count}")
        print(f"   Attachments: {attachments_count}")
        
        # 2. Show admin users that will be preserved
        print("\n👑 Admin users that will be preserved:")
        admin_users = list(db["users"].find({"is_admin": True}))
        for admin in admin_users:
            print(f"   - {admin.get('username', 'N/A')} ({admin.get('email', 'N/A')})")
        
        if not admin_users:
            print("   ⚠️  WARNING: No admin users found! This operation will delete all users.")
            confirm = input("\n   Do you want to continue anyway? (type 'YES' to confirm): ")
            if confirm != 'YES':
                print("   ❌ Operation cancelled.")
                return
        
        # 3. Confirm deletion
        print(f"\n⚠️  This will delete:")
        print(f"   - {tickets_count} tickets")
        print(f"   - {comments_count} comments") 
        print(f"   - {notifications_count} notifications")
        print(f"   - {attachments_count} attachments")
        print(f"   - {users_count - admin_count} non-admin users")
        
        confirm = input("\nAre you sure you want to proceed? (type 'YES' to confirm): ")
        if confirm != 'YES':
            print("❌ Operation cancelled.")
            return
        
        print("\n🗑️  Starting cleanup operations...")
        
        # 4. Delete collections (except admin users)
        operations = []
        
        # Delete all tickets
        result = db["tickets"].delete_many({})
        operations.append(f"Deleted {result.deleted_count} tickets")
        
        # Delete all comments
        result = db["comments"].delete_many({})
        operations.append(f"Deleted {result.deleted_count} comments")
        
        # Delete all notifications
        result = db["notifications"].delete_many({})
        operations.append(f"Deleted {result.deleted_count} notifications")
        
        # Delete all attachments
        result = db["attachments"].delete_many({})
        operations.append(f"Deleted {result.deleted_count} attachments")
        
        # Delete non-admin users
        result = db["users"].delete_many({"is_admin": {"$ne": True}})
        operations.append(f"Deleted {result.deleted_count} non-admin users")
        
        # 5. Show results
        print("\n✅ Cleanup completed successfully!")
        print("=" * 50)
        for operation in operations:
            print(f"   ✓ {operation}")
        
        # 6. Show final state
        print("\n📊 Final database state:")
        users_count = db["users"].count_documents({})
        admin_count = db["users"].count_documents({"is_admin": True})
        tickets_count = db["tickets"].count_documents({})
        comments_count = db["comments"].count_documents({})
        notifications_count = db["notifications"].count_documents({})
        attachments_count = db["attachments"].count_documents({})
        
        print(f"   Users: {users_count} (Admins: {admin_count})")
        print(f"   Tickets: {tickets_count}")
        print(f"   Comments: {comments_count}")
        print(f"   Notifications: {notifications_count}")
        print(f"   Attachments: {attachments_count}")
        
        print("\n🎉 Database cleanup completed! Only admin users remain.")
        
    except Exception as e:
        print(f"❌ Error during cleanup: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Main function."""
    print("🧹 AI Ticket System - Database Cleanup")
    print("=" * 50)
    print("This script will delete ALL data except admin users.")
    print("Make sure you have a backup if needed!")
    print()
    
    try:
        clean_database()
    except KeyboardInterrupt:
        print("\n❌ Operation cancelled by user.")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
