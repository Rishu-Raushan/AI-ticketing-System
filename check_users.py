#!/usr/bin/env python3

from app.core.database import db

def check_users():
    """Check current users in the database"""
    try:
        print("📋 Current users in database:")
        print("=" * 50)
        
        users = list(db["users"].find({}, {'username': 1, 'email': 1, 'is_admin': 1}))
        
        for user in users:
            username = user.get('username', 'N/A')
            email = user.get('email', 'N/A')
            is_admin = user.get('is_admin', False)
            role = 'admin' if is_admin else 'user'
            print(f"  - {username} ({email}) - {role}")
        
        print(f"\n📊 Total users: {len(users)}")
        admin_count = len([u for u in users if u.get('is_admin') == True])
        print(f"📊 Admin users: {admin_count}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_users()
