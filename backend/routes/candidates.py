from fastapi import APIRouter, HTTPException, status, Request, Depends, Query, UploadFile, File
from fastapi.responses import Response
from models import (
    CandidateCreate,
    CandidateUpdate,
    Candidate,
    CandidateResponse,
    CandidateStatus,
    UserRole
)
from auth_utils import get_current_user, RoleChecker
from datetime import datetime
from typing import Optional
import uuid
import base64

router = APIRouter()

# Role checks - All authenticated users can view candidates
# Only certain roles can create/edit
recruiter_roles = RoleChecker([
    UserRole.CLIENT_ADMIN, 
    UserRole.CLIENT_USER,
    UserRole.VENDOR_ADMIN, 
    UserRole.VENDOR_RECRUITER,
    UserRole.SUPER_ADMIN
])

@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_candidate(
    request: Request,
    candidate_data: CandidateCreate,
    current_user: dict = Depends(recruiter_roles)
):
    """
    Create a new candidate profile.
    """
    db = request.state.db
    
    # Check if candidate with same email already exists in tenant
    existing_candidate = await db.candidates.find_one({
        "email": candidate_data.email,
        "tenant_id": current_user["tenant_id"]
    })
    
    if existing_candidate:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Candidate with this email already exists"
        )
    
    # Create candidate
    candidate = {
        "id": str(uuid.uuid4()),
        "tenant_id": current_user["tenant_id"],
        "created_by": current_user["id"],
        "first_name": candidate_data.first_name,
        "last_name": candidate_data.last_name,
        "email": candidate_data.email,
        "phone": candidate_data.phone,
        "location_city": candidate_data.location_city,
        "location_state": candidate_data.location_state,
        "location_country": candidate_data.location_country,
        "linkedin_url": candidate_data.linkedin_url,
        "portfolio_url": candidate_data.portfolio_url,
        "current_title": candidate_data.current_title,
        "current_company": candidate_data.current_company,
        "total_experience": candidate_data.total_experience,
        "skills": candidate_data.skills,
        "education": candidate_data.education,
        "certifications": candidate_data.certifications,
        "expected_salary": candidate_data.expected_salary,
        "salary_currency": candidate_data.salary_currency,
        "availability": candidate_data.availability,
        "willing_to_relocate": candidate_data.willing_to_relocate,
        "work_authorization": candidate_data.work_authorization,
        "notes": candidate_data.notes,
        "status": CandidateStatus.ACTIVE.value,
        "resume_filename": None,
        "resume_content": None,
        "resume_content_type": None,
        "resume_uploaded_at": None,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    await db.candidates.insert_one(candidate)
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": current_user["tenant_id"],
        "user_id": current_user["id"],
        "action": "candidate_created",
        "resource_type": "candidate",
        "resource_id": candidate["id"],
        "details": {"email": candidate["email"], "name": f"{candidate['first_name']} {candidate['last_name']}"},
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {
        "message": "Candidate created successfully",
        "candidate_id": candidate["id"]
    }

@router.get("/", response_model=list[CandidateResponse])
async def list_candidates(
    request: Request,
    current_user: dict = Depends(get_current_user),
    status_filter: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    skills: Optional[str] = Query(None),  # comma-separated skills
    skip: int = 0,
    limit: int = 100
):
    """
    List candidates with optional filters.
    """
    db = request.state.db
    
    # Build query
    query = {"tenant_id": current_user["tenant_id"]}
    
    if status_filter:
        query["status"] = status_filter
    
    # Search by name or email
    if search:
        query["$or"] = [
            {"first_name": {"$regex": search, "$options": "i"}},
            {"last_name": {"$regex": search, "$options": "i"}},
            {"email": {"$regex": search, "$options": "i"}}
        ]
    
    # Filter by skills
    if skills:
        skill_list = [s.strip() for s in skills.split(",")]
        query["skills"] = {"$in": skill_list}
    
    candidates = await db.candidates.find(query).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    
    # Convert to response format (exclude resume_content)
    result = []
    for cand in candidates:
        has_resume = bool(cand.get("resume_content"))
        cand_response = CandidateResponse(
            id=cand["id"],
            first_name=cand["first_name"],
            last_name=cand["last_name"],
            email=cand["email"],
            phone=cand.get("phone"),
            location_city=cand.get("location_city"),
            location_state=cand.get("location_state"),
            location_country=cand.get("location_country"),
            linkedin_url=cand.get("linkedin_url"),
            portfolio_url=cand.get("portfolio_url"),
            current_title=cand.get("current_title"),
            current_company=cand.get("current_company"),
            total_experience=cand.get("total_experience"),
            skills=cand.get("skills", []),
            education=cand.get("education"),
            certifications=cand.get("certifications", []),
            expected_salary=cand.get("expected_salary"),
            salary_currency=cand.get("salary_currency", "USD"),
            availability=cand.get("availability"),
            willing_to_relocate=cand.get("willing_to_relocate", False),
            work_authorization=cand.get("work_authorization"),
            notes=cand.get("notes"),
            tenant_id=cand["tenant_id"],
            created_by=cand["created_by"],
            status=cand["status"],
            resume_filename=cand.get("resume_filename"),
            resume_uploaded_at=cand.get("resume_uploaded_at"),
            created_at=cand["created_at"],
            updated_at=cand["updated_at"],
            has_resume=has_resume
        )
        result.append(cand_response)
    
    return result

@router.get("/{candidate_id}", response_model=CandidateResponse)
async def get_candidate(
    request: Request,
    candidate_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get candidate details (without resume content).
    """
    db = request.state.db
    
    candidate = await db.candidates.find_one({"id": candidate_id})
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if candidate["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot access candidates from other tenants"
            )
    
    has_resume = bool(candidate.get("resume_content"))
    
    return CandidateResponse(
        id=candidate["id"],
        first_name=candidate["first_name"],
        last_name=candidate["last_name"],
        email=candidate["email"],
        phone=candidate.get("phone"),
        location_city=candidate.get("location_city"),
        location_state=candidate.get("location_state"),
        location_country=candidate.get("location_country"),
        linkedin_url=candidate.get("linkedin_url"),
        portfolio_url=candidate.get("portfolio_url"),
        current_title=candidate.get("current_title"),
        current_company=candidate.get("current_company"),
        total_experience=candidate.get("total_experience"),
        skills=candidate.get("skills", []),
        education=candidate.get("education"),
        certifications=candidate.get("certifications", []),
        expected_salary=candidate.get("expected_salary"),
        salary_currency=candidate.get("salary_currency", "USD"),
        availability=candidate.get("availability"),
        willing_to_relocate=candidate.get("willing_to_relocate", False),
        work_authorization=candidate.get("work_authorization"),
        notes=candidate.get("notes"),
        tenant_id=candidate["tenant_id"],
        created_by=candidate["created_by"],
        status=candidate["status"],
        resume_filename=candidate.get("resume_filename"),
        resume_uploaded_at=candidate.get("resume_uploaded_at"),
        created_at=candidate["created_at"],
        updated_at=candidate["updated_at"],
        has_resume=has_resume
    )

@router.put("/{candidate_id}", response_model=CandidateResponse)
async def update_candidate(
    request: Request,
    candidate_id: str,
    candidate_data: CandidateUpdate,
    current_user: dict = Depends(recruiter_roles)
):
    """
    Update candidate information.
    """
    db = request.state.db
    
    candidate = await db.candidates.find_one({"id": candidate_id})
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if candidate["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot update candidates from other tenants"
            )
    
    # Update only provided fields
    update_data = candidate_data.model_dump(exclude_unset=True)
    if update_data:
        # Convert status enum to value
        if "status" in update_data and update_data["status"]:
            update_data["status"] = update_data["status"].value
        
        update_data["updated_at"] = datetime.utcnow()
        
        await db.candidates.update_one(
            {"id": candidate_id},
            {"$set": update_data}
        )
        
        # Create audit log
        audit_log = {
            "id": str(uuid.uuid4()),
            "tenant_id": current_user["tenant_id"],
            "user_id": current_user["id"],
            "action": "candidate_updated",
            "resource_type": "candidate",
            "resource_id": candidate_id,
            "details": {"updated_fields": list(update_data.keys())},
            "timestamp": datetime.utcnow()
        }
        await db.audit_logs.insert_one(audit_log)
    
    updated_candidate = await db.candidates.find_one({"id": candidate_id})
    has_resume = bool(updated_candidate.get("resume_content"))
    
    return CandidateResponse(
        id=updated_candidate["id"],
        first_name=updated_candidate["first_name"],
        last_name=updated_candidate["last_name"],
        email=updated_candidate["email"],
        phone=updated_candidate.get("phone"),
        location_city=updated_candidate.get("location_city"),
        location_state=updated_candidate.get("location_state"),
        location_country=updated_candidate.get("location_country"),
        linkedin_url=updated_candidate.get("linkedin_url"),
        portfolio_url=updated_candidate.get("portfolio_url"),
        current_title=updated_candidate.get("current_title"),
        current_company=updated_candidate.get("current_company"),
        total_experience=updated_candidate.get("total_experience"),
        skills=updated_candidate.get("skills", []),
        education=updated_candidate.get("education"),
        certifications=updated_candidate.get("certifications", []),
        expected_salary=updated_candidate.get("expected_salary"),
        salary_currency=updated_candidate.get("salary_currency", "USD"),
        availability=updated_candidate.get("availability"),
        willing_to_relocate=updated_candidate.get("willing_to_relocate", False),
        work_authorization=updated_candidate.get("work_authorization"),
        notes=updated_candidate.get("notes"),
        tenant_id=updated_candidate["tenant_id"],
        created_by=updated_candidate["created_by"],
        status=updated_candidate["status"],
        resume_filename=updated_candidate.get("resume_filename"),
        resume_uploaded_at=updated_candidate.get("resume_uploaded_at"),
        created_at=updated_candidate["created_at"],
        updated_at=updated_candidate["updated_at"],
        has_resume=has_resume
    )

@router.post("/{candidate_id}/upload-resume")
async def upload_resume(
    request: Request,
    candidate_id: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(recruiter_roles)
):
    """
    Upload resume for candidate (stored as Base64).
    """
    db = request.state.db
    
    candidate = await db.candidates.find_one({"id": candidate_id})
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if candidate["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot upload resume for candidates from other tenants"
            )
    
    # Read file content
    file_content = await file.read()
    
    # Check file size (limit to 10MB)
    if len(file_content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size exceeds 10MB limit"
        )
    
    # Encode to Base64
    encoded_content = base64.b64encode(file_content).decode('utf-8')
    
    # Update candidate with resume
    await db.candidates.update_one(
        {"id": candidate_id},
        {
            "$set": {
                "resume_filename": file.filename,
                "resume_content": encoded_content,
                "resume_content_type": file.content_type,
                "resume_uploaded_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
        }
    )
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": current_user["tenant_id"],
        "user_id": current_user["id"],
        "action": "resume_uploaded",
        "resource_type": "candidate",
        "resource_id": candidate_id,
        "details": {"filename": file.filename, "size": len(file_content)},
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {
        "message": "Resume uploaded successfully",
        "filename": file.filename
    }

@router.get("/{candidate_id}/download-resume")
async def download_resume(
    request: Request,
    candidate_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Download candidate resume.
    """
    db = request.state.db
    
    candidate = await db.candidates.find_one({"id": candidate_id})
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if candidate["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot access candidates from other tenants"
            )
    
    if not candidate.get("resume_content"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No resume available for this candidate"
        )
    
    # Decode Base64 content
    try:
        file_content = base64.b64decode(candidate["resume_content"])
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error decoding resume content"
        )
    
    # Return file
    return Response(
        content=file_content,
        media_type=candidate.get("resume_content_type", "application/octet-stream"),
        headers={
            "Content-Disposition": f"attachment; filename={candidate.get('resume_filename', 'resume')}"
        }
    )

@router.delete("/{candidate_id}")
async def delete_candidate(
    request: Request,
    candidate_id: str,
    current_user: dict = Depends(recruiter_roles)
):
    """
    Soft delete candidate (set status to INACTIVE).
    """
    db = request.state.db
    
    candidate = await db.candidates.find_one({"id": candidate_id})
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if candidate["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot delete candidates from other tenants"
            )
    
    # Soft delete
    await db.candidates.update_one(
        {"id": candidate_id},
        {"$set": {"status": CandidateStatus.INACTIVE.value, "updated_at": datetime.utcnow()}}
    )
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": current_user["tenant_id"],
        "user_id": current_user["id"],
        "action": "candidate_deleted",
        "resource_type": "candidate",
        "resource_id": candidate_id,
        "details": {"email": candidate["email"]},
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {"message": "Candidate deleted successfully"}
