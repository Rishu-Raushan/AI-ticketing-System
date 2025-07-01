import os
import json
import random
import asyncio
import warnings
warnings.filterwarnings('ignore')
from typing import TypedDict, Annotated, Sequence, List, Dict, Any, Optional, Union
from pydantic import BaseModel, Field

# Vertex AI and LangChain imports
from google.oauth2 import service_account
import vertexai
from vertexai.generative_models import GenerativeModel, Part
from langchain_core.prompts import PromptTemplate, ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from langchain_google_vertexai import ChatVertexAI, VertexAIEmbeddings

# Local imports
from app.config import (
    GOOGLE_CREDENTIALS_PATH, 
    PROJECT_ID, 
    MODEL_GEMINI, 
    EMBEDDING_MODEL,
    USE_GEMINI_FALLBACK,
    REGION
)
from app.models.ticket import TicketPriority, TicketType

# Initialize variables
llm = None
embedding_function = None
gemini_model = None

# Try to load Google Credentials and initialize Vertex AI client
try:
    # Only attempt to initialize the real API if not using fallback
    if not USE_GEMINI_FALLBACK:
        print("Initializing Gemini AI services...")
        # Load Google Credentials from the JSON key file path in .env
        credentials = service_account.Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH)
        
        # Initialize Vertex AI client with project ID and credentials
        vertexai.init(project=PROJECT_ID, credentials=credentials, location=REGION)
        
        # Initialize LLM and Embeddings using LangChain
        llm = ChatVertexAI(
            model_name=MODEL_GEMINI, 
            temperature=0.2,
            project=PROJECT_ID,
            location=REGION,
            credentials=credentials,
            max_retries=2
        )
        embedding_function = VertexAIEmbeddings(
            model_name=EMBEDDING_MODEL,
            project=PROJECT_ID,
            location=REGION,
            credentials=credentials
        )
        
        # Also initialize a direct Vertex AI model for more flexibility
        gemini_model = GenerativeModel(MODEL_GEMINI)
        
        print("Gemini AI services initialized successfully")
    else:
        print("Using fallback mode for Gemini AI services")
except Exception as e:
    print(f"Error initializing Gemini AI services: {str(e)}")
    print("Falling back to mock implementations")
    USE_GEMINI_FALLBACK = True


def get_gemini_suggestion(ticket_text: str) -> str:
    """
    Get AI suggestion for ticket handling.
    
    This function sends the ticket text to Gemini AI and returns suggestions
    for how to handle or resolve the ticket.
    """
    
    if USE_GEMINI_FALLBACK or llm is None:
        print("Using fallback mode for ticket suggestions")
        # Fallback implementation that returns pre-defined responses based on keywords
        text_lower = ticket_text.lower()
        
        if "database" in text_lower:
            return "This appears to be a database issue. Check connection strings and database permissions. Make sure the database service is running and accessible from your application server."
        elif "error" in text_lower or "crash" in text_lower:
            return "This is likely a bug that needs debugging. Check application logs for error messages and stack traces. Look for recent code changes that might have introduced this issue."
        elif "slow" in text_lower or "performance" in text_lower:
            return "This is a performance issue. Consider optimizing database queries, adding caching, or checking for resource bottlenecks (CPU, memory, disk I/O)."
        elif "api" in text_lower or "endpoint" in text_lower:
            return "This appears to be an API-related issue. Check the API documentation, verify the endpoint URLs, and ensure you're sending the correct request format and parameters."
        elif "login" in text_lower or "auth" in text_lower or "password" in text_lower:
            return "This is an authentication issue. Verify credentials, check session management, and ensure your auth flow is working correctly."
        else:
            return "I'd recommend gathering more information about this issue. Ask the user for steps to reproduce, error messages, and the impact on their workflow. This will help in troubleshooting effectively."
    
    try:
        # Use the LangChain abstraction for simpler use cases
        prompt_template = """
        You are an experienced technical support specialist. Based on the following ticket description, 
        provide a helpful suggestion for how to handle or troubleshoot the issue. 
        Be specific, professional, and focus on actionable steps.
        
        Ticket description: {ticket_text}
        
        Your suggestion:
        """
        
        prompt = PromptTemplate.from_template(prompt_template)
        chain = prompt | llm | StrOutputParser()
        
        return chain.invoke({"ticket_text": ticket_text})
    except Exception as e:
        print(f"Error calling Gemini API: {str(e)}")
        return "I'm unable to process this request at the moment. Please try again later or contact technical support."


# Define the output schema for ticket analysis
class TicketAnalysisOutput(BaseModel):
    required_skills: List[str] = Field(description="List of technical skills required to handle the ticket")
    priority: str = Field(description="Priority level: low, medium, high, or critical")
    notes: str = Field(description="Helpful notes for the assignee on how to handle the ticket")
    ticket_type: str = Field(description="Classification of the ticket type (e.g., bug, feature request, question)")


async def analyze_ticket_content(title: str, description: str) -> Dict[str, Any]:
    """
    Analyze ticket content using Gemini AI to determine:
    - Required skills
    - Priority
    - Helpful notes
    - Ticket type
    """
    
    if USE_GEMINI_FALLBACK or llm is None:
        # Fallback implementation that generates deterministic mock results
        print("Using fallback mode for ticket analysis")
        
        # Generate skill requirements based on keywords in the ticket
        skills = []
        
        # Check title and description for common technical terms
        text = (title + " " + description).lower()
        
        if "database" in text or "sql" in text or "query" in text:
            skills.append("database")
        if "api" in text or "endpoint" in text or "http" in text:
            skills.append("api")
        if "ui" in text or "css" in text or "layout" in text or "button" in text:
            skills.append("frontend")
        if "server" in text or "deploy" in text or "cloud" in text:
            skills.append("devops")
        if "error" in text or "bug" in text or "crash" in text:
            skills.append("debugging")
        if "slow" in text or "performance" in text:
            skills.append("performance optimization")
        
        # Add at least one skill if none detected
        if not skills:
            skills.append("general support")
        
        # Determine priority based on keywords
        priority = TicketPriority.medium.value
        if "urgent" in text or "critical" in text or "emergency" in text or "broken" in text:
            priority = TicketPriority.high.value
        elif "crash" in text or "error" in text or "doesn't work" in text:
            priority = TicketPriority.medium.value
        elif "enhancement" in text or "feature" in text or "would be nice" in text:
            priority = TicketPriority.low.value
        
        # Determine ticket type
        ticket_type = TicketType.support.value
        if "error" in text or "fix" in text or "doesn't work" in text or "broken" in text:
            ticket_type = TicketType.bug.value
        elif "feature" in text or "add" in text or "enhance" in text or "improve" in text:
            ticket_type = TicketType.feature.value
        elif "how" in text or "what" in text or "why" in text or "?" in text:
            ticket_type = TicketType.question.value
        
        return {
            "required_skills": skills,
            "priority": priority,
            "notes": f"This ticket appears to be a {ticket_type} related to {', '.join(skills)}. Handle according to standard procedures for {priority} priority tickets.",
            "ticket_type": ticket_type
        }
    
    try:
        # Use structured output for consistent results
        structured_llm = llm.with_structured_output(TicketAnalysisOutput)
        
        # Create a prompt template for ticket analysis
        analysis_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an AI ticket analysis system for a helpdesk. 
            Analyze the ticket content and extract the following information:
            1. Required skills to handle the ticket (programming languages, technologies, domains)
            2. Priority level (low, medium, high, critical)
            3. Helpful notes for the person who will handle the ticket
            4. Ticket type classification (bug, feature_request, question, support, other)
            
            Be precise and format your response exactly as requested."""),
            ("human", "Title: {title}\nDescription: {description}"),
        ])
        
        # Chain the prompt and the structured LLM
        analysis_chain = analysis_prompt | structured_llm
        
        # Invoke the chain asynchronously
        result = await analysis_chain.ainvoke({
            "title": title,
            "description": description
        })
        
        # Convert the result to a dictionary if it's not already
        if isinstance(result, dict):
            # Already a dict
            result_dict = result
        elif hasattr(result, "model_dump"):
            # For newer Pydantic versions
            result_dict = result.model_dump()
        elif hasattr(result, "dict"):
            # For older Pydantic versions
            result_dict = result.dict()
        else:
            # Fallback if it's neither a dict nor has model_dump/dict methods
            print(f"Warning: Unexpected result type: {type(result)}")
            result_dict = {
                "required_skills": ["general support"],
                "priority": "medium",
                "notes": "AI analysis returned an unexpected format.",
                "ticket_type": "other"
            }
            result_dict = dict(result)
        
        # Ensure priority is valid
        if result_dict.get("priority") not in [p.value for p in TicketPriority]:
            result_dict["priority"] = TicketPriority.medium.value
        
        return result_dict
    
    except Exception as e:
        print(f"Error analyzing ticket: {str(e)}")
        # Return default values if analysis fails
        return {
            "required_skills": ["general support"],
            "priority": TicketPriority.medium.value,
            "notes": "AI analysis failed, please review the ticket manually.",
            "ticket_type": TicketType.other.value
        }

# Function to retry Gemini API calls with exponential backoff
async def retry_with_backoff(func, *args, max_retries=3, **kwargs):
    """Helper function to retry API calls with exponential backoff"""
    retry_count = 0
    base_wait_time = 1  # Start with 1 second wait
    
    while retry_count < max_retries:
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            retry_count += 1
            if retry_count >= max_retries:
                print(f"Max retries reached. Last error: {str(e)}")
                raise
            
            # Calculate wait time with exponential backoff and jitter
            wait_time = base_wait_time * (2 ** (retry_count - 1)) + random.uniform(0, 1)
            print(f"Retry {retry_count}/{max_retries} after {wait_time:.2f}s. Error: {str(e)}")
            await asyncio.sleep(wait_time)
