from fastapi import APIRouter, Depends, Body, HTTPException, status
from app.core.security import get_current_active_user
from app.services.gemini_service import get_gemini_suggestion, analyze_ticket_content, retry_with_backoff
from typing import Dict, Any, List
from pydantic import BaseModel
from app.config import USE_GEMINI_FALLBACK

router = APIRouter(prefix="/ai", tags=["ai"])

@router.post("/suggest")
async def suggest_ticket_solution(ticket_text: str, current_user: dict = Depends(get_current_active_user)):
    """
    Get AI-generated suggestions for resolving a ticket based on the ticket text.
    """
    try:
        suggestion = get_gemini_suggestion(ticket_text)
        return {"suggestion": suggestion, "using_fallback": USE_GEMINI_FALLBACK}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate suggestion: {str(e)}"
        )

class TicketAnalysisRequest(BaseModel):
    title: str
    description: str

@router.post("/analyze-ticket", response_model=Dict[str, Any])
async def analyze_ticket(
    ticket_data: TicketAnalysisRequest = Body(...),
    current_user: dict = Depends(get_current_active_user)
):
    """
    Analyze ticket content using AI to determine required skills, priority, and helpful notes.
    This can be used before submitting a ticket or for analyzing existing tickets.
    """
    try:
        # Use retry with backoff for better reliability
        result = await analyze_ticket_content(ticket_data.title, ticket_data.description)
        
        # Add metadata about the analysis
        result["using_fallback"] = USE_GEMINI_FALLBACK
        
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze ticket: {str(e)}"
        )

class BulkTicketAnalysisRequest(BaseModel):
    tickets: List[TicketAnalysisRequest]

@router.post("/analyze-bulk", response_model=List[Dict[str, Any]])
async def analyze_multiple_tickets(
    request: BulkTicketAnalysisRequest = Body(...),
    current_user: dict = Depends(get_current_active_user)
):
    """
    Analyze multiple tickets at once.
    This is useful for batch processing or when migrating tickets from another system.
    """
    if not current_user.get("is_admin") and not current_user.get("is_moderator"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators and moderators can use bulk analysis"
        )
    
    results = []
    for ticket in request.tickets:
        try:
            result = await analyze_ticket_content(ticket.title, ticket.description)
            result["title"] = ticket.title  # Include the title for reference
            results.append(result)
        except Exception as e:
            # Continue processing other tickets even if one fails
            results.append({
                "title": ticket.title,
                "error": str(e),
                "required_skills": ["general support"],
                "priority": "medium",
                "notes": f"AI analysis failed: {str(e)}",
                "ticket_type": "other"
            })
    
    return results

@router.get("/system-status")
async def ai_system_status(current_user: dict = Depends(get_current_active_user)):
    """
    Get the status of the AI system, including fallback mode and configuration.
    """
    from app.config import MODEL_GEMINI, REGION, PROJECT_ID
    
    return {
        "using_fallback": USE_GEMINI_FALLBACK,
        "model": MODEL_GEMINI,
        "region": REGION,
        "project_id": PROJECT_ID if not USE_GEMINI_FALLBACK else None,
        "status": "operational" if not USE_GEMINI_FALLBACK else "fallback"
    }
