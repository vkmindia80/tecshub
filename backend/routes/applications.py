from fastapi import APIRouter, HTTPException, status, Request, Depends, Query
from typing import Optional, List
from models import (
    ApplicationCreate,
    ApplicationUpdate,
    Application,
    ApplicationResponse,
    ApplicationStatus,
    UserRole
)
from auth_utils import get_current_user, RoleChecker
from datetime import datetime
import uuid

router = APIRouter()

# Role checks - Recruiters can submit, clients can review
recruiter_roles = RoleChecker([
    UserRole.VENDOR_ADMIN,
    UserRole.VENDOR_RECRUITER,
    UserRole.CLIENT_ADMIN,
    UserRole.CLIENT_USER,
    UserRole.SUPER_ADMIN
])

client_roles = RoleChecker([
    UserRole.CLIENT_ADMIN,
    UserRole.CLIENT_USER,
    UserRole.SUPER_ADMIN
])

@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def submit_application(
    request: Request,
    application_data: ApplicationCreate,
    current_user: dict = Depends(recruiter_roles)
):
    """
    Submit a candidate to a requisition (create application).
    Vendors/recruiters can submit candidates to jobs.
    """
    db = request.state.db
    
    # Verify requisition exists and is open
    requisition = await db.requisitions.find_one({"id": application_data.requisition_id})
    if not requisition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requisition not found"
        )
    
    if requisition["status"] not in ["open", "approved"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only submit to open requisitions"
        )
    
    # Verify candidate exists
    candidate = await db.candidates.find_one({"id": application_data.candidate_id})
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    # Check for duplicate application
    existing_application = await db.applications.find_one({
        "requisition_id": application_data.requisition_id,
        "candidate_id": application_data.candidate_id,
        "tenant_id": requisition["tenant_id"]
    })
    
    if existing_application:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Candidate already applied to this requisition"
        )
    
    # Create application
    application = {
        "id": str(uuid.uuid4()),
        "tenant_id": requisition["tenant_id"],
        "requisition_id": application_data.requisition_id,
        "candidate_id": application_data.candidate_id,
        "submitted_by": current_user["id"],
        "cover_letter": application_data.cover_letter,
        "notes": application_data.notes,
        "status": ApplicationStatus.SUBMITTED.value,
        "rejection_reason": None,
        "reviewed_by": None,
        "reviewed_at": None,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    await db.applications.insert_one(application)
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": requisition["tenant_id"],
        "user_id": current_user["id"],
        "action": "application_submitted",
        "resource_type": "application",
        "resource_id": application["id"],
        "details": {
            "requisition_id": application_data.requisition_id,
            "candidate_id": application_data.candidate_id,
            "requisition_title": requisition["title"]
        },
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {
        "message": "Application submitted successfully",
        "application_id": application["id"]
    }

@router.get("/", response_model=List[ApplicationResponse])
async def list_applications(
    request: Request,
    current_user: dict = Depends(get_current_user),
    requisition_id: Optional[str] = Query(None),
    candidate_id: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None),
    skip: int = 0,
    limit: int = 100
):
    """
    List applications based on user role.
    - Clients see applications for their requisitions
    - Vendors see applications they submitted
    """
    db = request.state.db
    
    # Build query based on role and tenant
    query = {"tenant_id": current_user["tenant_id"]}
    
    # Vendor users only see their own submissions
    if current_user["role"] in [UserRole.VENDOR_ADMIN.value, UserRole.VENDOR_RECRUITER.value]:
        # For vendors, we need to check if they submitted it or if it's from their team
        # For now, show applications from their tenant
        vendor_users = await db.users.find({"tenant_id": current_user["tenant_id"]}).to_list(length=1000)
        vendor_user_ids = [u["id"] for u in vendor_users]
        query["submitted_by"] = {"$in": vendor_user_ids}
    
    if requisition_id:
        query["requisition_id"] = requisition_id
    
    if candidate_id:
        query["candidate_id"] = candidate_id
    
    if status_filter:
        query["status"] = status_filter
    
    applications = await db.applications.find(query).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    
    # Enrich with candidate and requisition details
    result = []
    for app in applications:
        candidate = await db.candidates.find_one({"id": app["candidate_id"]})
        requisition = await db.requisitions.find_one({"id": app["requisition_id"]})
        submitter = await db.users.find_one({"id": app["submitted_by"]})
        
        app_response = ApplicationResponse(**app)
        app_response.candidate_name = f"{candidate['first_name']} {candidate['last_name']}" if candidate else None
        app_response.candidate_email = candidate["email"] if candidate else None
        app_response.requisition_title = requisition["title"] if requisition else None
        app_response.submitted_by_name = f"{submitter['first_name']} {submitter['last_name']}" if submitter else None
        
        result.append(app_response)
    
    return result

@router.get("/{application_id}", response_model=ApplicationResponse)
async def get_application(
    request: Request,
    application_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get application details with full candidate and requisition info.
    """
    db = request.state.db
    
    application = await db.applications.find_one({"id": application_id})
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if application["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot access applications from other tenants"
            )
        
        # Vendors can only see their own submissions
        if current_user["role"] in [UserRole.VENDOR_ADMIN.value, UserRole.VENDOR_RECRUITER.value]:
            vendor_users = await db.users.find({"tenant_id": current_user["tenant_id"]}).to_list(length=1000)
            vendor_user_ids = [u["id"] for u in vendor_users]
            if application["submitted_by"] not in vendor_user_ids:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Cannot access applications from other vendors"
                )
    
    # Enrich with details
    candidate = await db.candidates.find_one({"id": application["candidate_id"]})
    requisition = await db.requisitions.find_one({"id": application["requisition_id"]})
    submitter = await db.users.find_one({"id": application["submitted_by"]})
    
    app_response = ApplicationResponse(**application)
    app_response.candidate_name = f"{candidate['first_name']} {candidate['last_name']}" if candidate else None
    app_response.candidate_email = candidate["email"] if candidate else None
    app_response.requisition_title = requisition["title"] if requisition else None
    app_response.submitted_by_name = f"{submitter['first_name']} {submitter['last_name']}" if submitter else None
    
    return app_response

@router.put("/{application_id}/status", response_model=dict)
async def update_application_status(
    request: Request,
    application_id: str,
    new_status: ApplicationStatus,
    notes: Optional[str] = None,
    rejection_reason: Optional[str] = None,
    current_user: dict = Depends(client_roles)
):
    """
    Update application status (Client Admin/User only).
    Track who reviewed and when.
    """
    db = request.state.db
    
    application = await db.applications.find_one({"id": application_id})
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if application["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot update applications from other tenants"
            )
    
    now = datetime.utcnow()
    
    update_data = {
        "status": new_status.value,
        "reviewed_by": current_user["id"],
        "reviewed_at": now,
        "updated_at": now
    }
    
    if notes:
        # Append to existing notes
        existing_notes = application.get("notes", "")
        update_data["notes"] = f"{existing_notes}\n---\n[{now.isoformat()}] {current_user['first_name']} {current_user['last_name']}: {notes}" if existing_notes else f"[{now.isoformat()}] {current_user['first_name']} {current_user['last_name']}: {notes}"
    
    if rejection_reason and new_status == ApplicationStatus.REJECTED:
        update_data["rejection_reason"] = rejection_reason
    
    await db.applications.update_one(
        {"id": application_id},
        {"$set": update_data}
    )
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": application["tenant_id"],
        "user_id": current_user["id"],
        "action": "application_status_updated",
        "resource_type": "application",
        "resource_id": application_id,
        "details": {
            "previous_status": application["status"],
            "new_status": new_status.value,
            "rejection_reason": rejection_reason
        },
        "timestamp": now
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {
        "message": "Application status updated successfully",
        "new_status": new_status.value
    }

@router.post("/{application_id}/notes", response_model=dict)
async def add_application_note(
    request: Request,
    application_id: str,
    note: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Add a note to an application.
    """
    db = request.state.db
    
    application = await db.applications.find_one({"id": application_id})
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if application["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot add notes to applications from other tenants"
            )
    
    now = datetime.utcnow()
    existing_notes = application.get("notes", "")
    new_notes = f"{existing_notes}\n---\n[{now.isoformat()}] {current_user['first_name']} {current_user['last_name']}: {note}" if existing_notes else f"[{now.isoformat()}] {current_user['first_name']} {current_user['last_name']}: {note}"
    
    await db.applications.update_one(
        {"id": application_id},
        {"$set": {"notes": new_notes, "updated_at": now}}
    )
    
    return {"message": "Note added successfully"}

@router.get("/requisition/{requisition_id}/applications", response_model=List[ApplicationResponse])
async def get_requisition_applications(
    request: Request,
    requisition_id: str,
    current_user: dict = Depends(get_current_user),
    status_filter: Optional[str] = Query(None)
):
    """
    Get all applications for a specific requisition.
    """
    db = request.state.db
    
    # Verify requisition exists and user has access
    requisition = await db.requisitions.find_one({"id": requisition_id})
    if not requisition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requisition not found"
        )
    
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if requisition["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot access requisitions from other tenants"
            )
    
    # Build query
    query = {"requisition_id": requisition_id, "tenant_id": requisition["tenant_id"]}
    
    if status_filter:
        query["status"] = status_filter
    
    applications = await db.applications.find(query).sort("created_at", -1).to_list(length=1000)
    
    # Enrich with details
    result = []
    for app in applications:
        candidate = await db.candidates.find_one({"id": app["candidate_id"]})
        submitter = await db.users.find_one({"id": app["submitted_by"]})
        
        app_response = ApplicationResponse(**app)
        app_response.candidate_name = f"{candidate['first_name']} {candidate['last_name']}" if candidate else None
        app_response.candidate_email = candidate["email"] if candidate else None
        app_response.requisition_title = requisition["title"]
        app_response.submitted_by_name = f"{submitter['first_name']} {submitter['last_name']}" if submitter else None
        
        result.append(app_response)
    
    return result

@router.delete("/{application_id}")
async def withdraw_application(
    request: Request,
    application_id: str,
    current_user: dict = Depends(recruiter_roles)
):
    """
    Withdraw an application (set status to WITHDRAWN).
    """
    db = request.state.db
    
    application = await db.applications.find_one({"id": application_id})
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if application["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot withdraw applications from other tenants"
            )
        
        # Only submitter can withdraw
        if application["submitted_by"] != current_user["id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the submitter can withdraw this application"
            )
    
    await db.applications.update_one(
        {"id": application_id},
        {"$set": {"status": ApplicationStatus.WITHDRAWN.value, "updated_at": datetime.utcnow()}}
    )
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": application["tenant_id"],
        "user_id": current_user["id"],
        "action": "application_withdrawn",
        "resource_type": "application",
        "resource_id": application_id,
        "details": {"previous_status": application["status"]},
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {"message": "Application withdrawn successfully"}
