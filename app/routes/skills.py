from fastapi import APIRouter, Depends
from app.core.security import get_current_active_user

router = APIRouter(prefix="/skills", tags=["skills"])

@router.get("/list")
def list_skills(current_user: dict = Depends(get_current_active_user)):
    """Get a list of available skills for user/moderator assignment"""
    # This is a static list of common skills
    # In a real application, this would likely come from a database
    return [
        # Frontend
        "React", "Angular", "Vue", "JavaScript", "TypeScript", "HTML/CSS", "Responsive Design", 
        "UI/UX Design", "Redux", "WebSockets", "Jest", "Cypress", "Material UI", "Bootstrap",
        
        # Backend
        "Node.js", "Express", "Django", "Flask", "FastAPI", "Spring Boot", "Laravel", 
        "ASP.NET", "Ruby on Rails", "GraphQL", "REST API", "API Design",
        
        # Databases
        "MongoDB", "MySQL", "PostgreSQL", "SQL", "NoSQL", "Redis", "Elasticsearch",
        "Database Design", "ORM", "Data Modeling",
        
        # DevOps/Cloud
        "AWS", "Azure", "Google Cloud", "Docker", "Kubernetes", "CI/CD", "Jenkins",
        "GitHub Actions", "Terraform", "Infrastructure as Code", "Monitoring", "Logging",
        
        # Languages
        "Java", "Python", "C#", "PHP", "Go", "Rust", "C++", "Kotlin", "Swift",
        
        # Mobile
        "React Native", "Flutter", "iOS", "Android", "Mobile App Development", "Xamarin",
        
        # Data Science
        "Machine Learning", "Data Analysis", "Data Visualization", "AI", "NLP",
        "TensorFlow", "PyTorch", "scikit-learn", "Pandas", "NumPy",
        
        # Other
        "Security", "Testing", "QA", "Accessibility", "Blockchain", "Performance Optimization",
        "Microservices", "Project Management", "Agile", "Scrum"
    ]
