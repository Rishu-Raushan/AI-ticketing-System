#!/usr/bin/env python3
"""
Test the simplified no-skill-match workflow: assign to admin for manual assignment
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import db
from datetime import datetime
from bson import ObjectId

def test_simplified_assignment():
    print("=== Testing Simplified No-Skill-Match Assignment ===\n")
    
    # 1. Check current system state
    moderators = list(db["users"].find({"is_moderator": True, "is_active": True}))
    admins = list(db["users"].find({"is_admin": True, "is_active": True}))
    
    print("📊 Current System State:")
    print(f"   Moderators: {len(moderators)}")
    for mod in moderators:
        print(f"     - {mod['username']}: {mod.get('skills', [])}")
    
    print(f"   Admins: {len(admins)}")
    for admin in admins:
        print(f"     - {admin['username']}")
    
    # 2. Simulate creating a ticket with non-matching skills
    test_user = db["users"].find_one({"username": "testuser123"})
    
    if test_user:
        unique_skills = ["quantum-computing", "blockchain-development", "advanced-ai"]
        
        print(f"\n🎫 Simulating Ticket Creation:")
        print(f"   Required Skills: {unique_skills}")
        print(f"   (These don't match any moderator)")
        
        # Create ticket directly in database to test assignment logic
        ticket_data = {
            "title": "Advanced Quantum Blockchain AI Project",
            "description": "Need help with quantum computing algorithms integrated with blockchain and advanced AI systems.",
            "status": "open",
            "priority": "medium",
            "owner_id": str(test_user["_id"]),
            "assigned_to_id": "",
            "required_skills": unique_skills,
            "ai_notes": "This requires specialized expertise in cutting-edge technologies.",
            "ticket_type": "support",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = db["tickets"].insert_one(ticket_data)
        ticket_id = str(result.inserted_id)
        
        print(f"   ✅ Ticket Created: {ticket_id}")
        
        # 3. Simulate the assignment logic
        print(f"\n🔄 Assignment Process:")
        
        # Check if any moderator has matching skills
        matching_moderators = []
        for mod in moderators:
            mod_skills = mod.get('skills', [])
            if any(skill in mod_skills for skill in unique_skills):
                matching_moderators.append(mod)
        
        if matching_moderators:
            print(f"   ✅ Found {len(matching_moderators)} matching moderators")
        else:
            print(f"   ❌ No moderators found with matching skills")
            print(f"   🛡️ Assigning to admin for manual assignment...")
            
            # Assign to first admin
            if admins:
                admin = admins[0]
                
                # Update ticket
                db["tickets"].update_one(
                    {"_id": ObjectId(ticket_id)},
                    {"$set": {
                        "assigned_to_id": str(admin["_id"]),
                        "needs_manual_assignment": True,
                        "admin_notes": f"No moderator found with skills: {', '.join(unique_skills)}"
                    }}
                )
                
                # Add admin comment
                from app.services.ticket_service import add_comment
                add_comment(ticket_id, str(admin["_id"]), 
                           f"🛡️ ADMIN REVIEW: This ticket requires expertise in {', '.join(unique_skills)} which doesn't match any currently available moderator. I'll manually assign this to the most suitable expert and ensure you get the best help possible.")
                
                print(f"   ✅ Assigned to admin: {admin['username']}")
                print(f"   📝 Admin comment added explaining the situation")
                print(f"   🏷️ Marked for manual reassignment")
        
        # 4. Show the final ticket state
        final_ticket = db["tickets"].find_one({"_id": ObjectId(ticket_id)})
        
        print(f"\n📋 Final Ticket State:")
        print(f"   ID: {ticket_id}")
        print(f"   Status: {final_ticket.get('status')}")
        print(f"   Assigned To: {final_ticket.get('assigned_to_id', 'None')}")
        print(f"   Needs Manual Assignment: {final_ticket.get('needs_manual_assignment', False)}")
        print(f"   Required Skills: {final_ticket.get('required_skills', [])}")
        print(f"   Admin Notes: {final_ticket.get('admin_notes', 'None')}")
        
        # 5. Show available admin actions
        print(f"\n🛠️ Available Admin Actions:")
        print(f"   1. View pending assignments: GET /tickets/admin/pending-assignment")
        print(f"   2. Reassign to moderator: POST /tickets/{ticket_id}/reassign")
        print(f"      - Body: {{\"moderator_id\": \"<moderator_id>\"}}")
        print(f"   3. Admin can manually pick the best moderator based on:")
        print(f"      - Workload balance")
        print(f"      - Related skills (even if not exact match)")
        print(f"      - Availability")
        print(f"      - Past performance")
        
        return ticket_id
    else:
        print("❌ Test user not found")
        return None

def show_workflow_summary():
    print(f"\n" + "="*60)
    print("📋 SIMPLIFIED WORKFLOW SUMMARY")
    print("="*60)
    
    print(f"\n🎯 When No Moderator Skills Match:")
    print(f"   1. ✅ Ticket is assigned to admin immediately")
    print(f"   2. ✅ Admin gets notification about manual assignment needed")
    print(f"   3. ✅ User sees admin comment explaining the situation")
    print(f"   4. ✅ Admin can then manually assign to best available moderator")
    print(f"   5. ✅ System tracks which tickets need manual attention")
    
    print(f"\n🛡️ Admin Benefits:")
    print(f"   ✅ Full control over specialized assignments")
    print(f"   ✅ Can consider factors beyond just skill matching")
    print(f"   ✅ Clear list of tickets needing manual assignment")
    print(f"   ✅ Professional communication to users")
    
    print(f"\n👤 User Experience:")
    print(f"   ✅ Ticket is never left unassigned")
    print(f"   ✅ Clear communication about why admin is involved")
    print(f"   ✅ Confidence that expert help is coming")
    print(f"   ✅ No confusion about assignment process")

if __name__ == "__main__":
    ticket_id = test_simplified_assignment()
    show_workflow_summary()
    
    if ticket_id:
        print(f"\n🎮 Demo Ticket Created: {ticket_id}")
        print(f"💻 Test the admin endpoints with this ticket ID")
