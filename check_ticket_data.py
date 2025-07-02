from app.core.database import db
from bson import ObjectId

# Check the ticket data structure
ticket_id = "686504e62322ab25a89b5160"
ticket = db['tickets'].find_one({'_id': ObjectId(ticket_id)})

if ticket:
    print("🎯 MULTI-ADMIN TICKET DATA STRUCTURE:")
    print("=" * 50)
    print(f"Ticket ID: {ticket['_id']}")
    print(f"Title: {ticket['title']}")
    print(f"Status: {ticket['status']}")
    print(f"assigned_to_id: {ticket.get('assigned_to_id')}")
    print(f"multiple_admin_assignment: {ticket.get('multiple_admin_assignment')}")
    print(f"all_assigned_admins: {ticket.get('all_assigned_admins')}")
    print(f"assignment_type: {ticket.get('assignment_type')}")
    print(f"needs_manual_assignment: {ticket.get('needs_manual_assignment')}")
    print(f"admin_notes: {ticket.get('admin_notes')}")
    print("=" * 50)
    
    # Check how many admins are in the list
    admin_list = ticket.get('all_assigned_admins', [])
    print(f"Total admins assigned: {len(admin_list)}")
    
    if admin_list:
        print("Admin IDs in assignment list:")
        for i, admin_id in enumerate(admin_list, 1):
            # Get admin info
            admin = db['users'].find_one({'_id': ObjectId(admin_id)})
            if admin:
                print(f"  {i}. {admin.get('username')} ({admin_id})")
            else:
                print(f"  {i}. Unknown admin ({admin_id})")
else:
    print("Ticket not found!")
