from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Request
from typing import Optional, List
import base64
import io
from pydantic import BaseModel
from auth_utils import get_current_active_user, RoleChecker
from models import UserRole
from ai_service import ai_service
import PyPDF2
import docx

router = APIRouter()

# Request/Response Models
class ResumeParseRequest(BaseModel):
    resume_text: str

class ResumeParseResponse(BaseModel):
    success: bool
    data: dict
    message: Optional[str] = None

class ResumeEnhanceRequest(BaseModel):
    resume_text: str
    job_description: str

class ResumeEnhanceResponse(BaseModel):
    success: bool
    data: dict
    message: Optional[str] = None

class CandidateMatchRequest(BaseModel):
    requisition_id: str
    top_n: Optional[int] = 10

class CandidateMatchResponse(BaseModel):
    success: bool
    matches: List[dict]
    message: Optional[str] = None

class JobDescriptionGenerateRequest(BaseModel):
    title: str
    department: str
    key_responsibilities: List[str]
    required_skills: List[str]
    experience_level: str

class JobDescriptionGenerateResponse(BaseModel):
    success: bool
    job_description: str
    message: Optional[str] = None

# Helper functions
def extract_text_from_pdf(file_content: bytes) -> str:
    """Extract text from PDF file"""
    try:
        pdf_file = io.BytesIO(file_content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to extract text from PDF: {str(e)}"
        )

def extract_text_from_docx(file_content: bytes) -> str:
    """Extract text from DOCX file"""
    try:
        docx_file = io.BytesIO(file_content)
        doc = docx.Document(docx_file)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text.strip()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to extract text from DOCX: {str(e)}"
        )

# Routes
@router.post("/parse-resume", response_model=ResumeParseResponse)
async def parse_resume(
    resume_text: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    current_user: dict = Depends(get_current_active_user)
):
    """
    Parse resume and extract structured information.
    Accepts either resume_text or file upload (PDF/DOCX).
    """
    if not resume_text and not file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either resume_text or file must be provided"
        )
    
    # Extract text from file if provided
    if file:
        file_content = await file.read()
        filename = file.filename.lower()
        
        if filename.endswith('.pdf'):
            resume_text = extract_text_from_pdf(file_content)
        elif filename.endswith('.docx'):
            resume_text = extract_text_from_docx(file_content)
        elif filename.endswith('.txt'):
            resume_text = file_content.decode('utf-8')
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unsupported file format. Please upload PDF, DOCX, or TXT file."
            )
    
    if not resume_text or len(resume_text.strip()) < 50:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Resume text is too short or empty"
        )
    
    try:
        parsed_data = await ai_service.parse_resume(resume_text)
        
        if "error" in parsed_data:
            return ResumeParseResponse(
                success=False,
                data=parsed_data,
                message="Failed to parse resume completely"
            )
        
        return ResumeParseResponse(
            success=True,
            data=parsed_data,
            message="Resume parsed successfully"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to parse resume: {str(e)}"
        )

@router.post("/enhance-resume", response_model=ResumeEnhanceResponse)
async def enhance_resume(
    request: ResumeEnhanceRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Analyze resume against job description and provide enhancement suggestions.
    """
    if not request.resume_text or not request.job_description:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Both resume_text and job_description are required"
        )
    
    try:
        enhancement_data = await ai_service.enhance_resume(
            request.resume_text,
            request.job_description
        )
        
        if "error" in enhancement_data:
            return ResumeEnhanceResponse(
                success=False,
                data=enhancement_data,
                message="Failed to enhance resume"
            )
        
        return ResumeEnhanceResponse(
            success=True,
            data=enhancement_data,
            message="Resume enhancement completed"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to enhance resume: {str(e)}"
        )

@router.post("/match-candidates", response_model=CandidateMatchResponse)
async def match_candidates(
    request: CandidateMatchRequest,
    req: Request,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Match candidates to a job requisition using AI-powered semantic matching.
    """
    db = req.state.db
    
    # Get requisition
    requisition = await db.requisitions.find_one({
        "id": request.requisition_id,
        "tenant_id": current_user["tenant_id"]
    })
    
    if not requisition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requisition not found"
        )
    
    # Get all active candidates for this tenant
    candidates_cursor = db.candidates.find({
        "tenant_id": current_user["tenant_id"],
        "status": "active"
    })
    
    candidates = await candidates_cursor.to_list(length=None)
    
    if not candidates:
        return CandidateMatchResponse(
            success=True,
            matches=[],
            message="No active candidates found"
        )
    
    # Build job description
    job_description = f"""
Title: {requisition.get('title', '')}
Description: {requisition.get('description', '')}
Department: {requisition.get('department', 'N/A')}
Employment Type: {requisition.get('employment_type', '')}
Location: {requisition.get('location_city', '')}, {requisition.get('location_state', '')}
Experience Required: {requisition.get('experience_min', 0)}-{requisition.get('experience_max', 0)} years
Education: {requisition.get('education_requirements', 'N/A')}
Additional Requirements: {requisition.get('additional_requirements', 'N/A')}
"""
    
    try:
        matches = await ai_service.match_candidates(
            job_description=job_description,
            required_skills=requisition.get('required_skills', []),
            candidates=candidates,
            top_n=request.top_n
        )
        
        return CandidateMatchResponse(
            success=True,
            matches=matches,
            message=f"Found {len(matches)} matching candidates"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to match candidates: {str(e)}"
        )

@router.post("/generate-job-description", response_model=JobDescriptionGenerateResponse)
async def generate_job_description(
    request: JobDescriptionGenerateRequest,
    current_user: dict = Depends(RoleChecker([UserRole.CLIENT_ADMIN, UserRole.CLIENT_USER]))
):
    """
    Generate a professional job description using AI.
    """
    if not request.title or not request.required_skills:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title and required_skills are mandatory"
        )
    
    try:
        job_description = await ai_service.generate_job_description(
            title=request.title,
            department=request.department,
            key_responsibilities=request.key_responsibilities,
            required_skills=request.required_skills,
            experience_level=request.experience_level
        )
        
        return JobDescriptionGenerateResponse(
            success=True,
            job_description=job_description,
            message="Job description generated successfully"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate job description: {str(e)}"
        )

@router.get("/health")
async def ai_health_check():
    """Check if AI service is configured properly"""
    return {
        "status": "healthy",
        "service": "AI Integration",
        "api_key_configured": bool(ai_service.api_key)
    }
