from fastapi import APIRouter, HTTPException, status, Request, Depends, Query
from typing import Optional
from models import (
    RequisitionCreate, 
    RequisitionUpdate, 
    Requisition, 
    RequisitionResponse,
    RequisitionStatus,
    UserRole
)
from auth_utils import get_current_user, RoleChecker
from datetime import datetime
import uuid

router = APIRouter()

# Role checks
client_roles = RoleChecker([UserRole.CLIENT_ADMIN, UserRole.CLIENT_USER, UserRole.SUPER_ADMIN])
admin_roles = RoleChecker([UserRole.CLIENT_ADMIN, UserRole.SUPER_ADMIN])

@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_requisition(
    request: Request,
    requisition_data: RequisitionCreate,
    current_user: dict = Depends(client_roles)
):
    """
    Create a new job requisition (Client Admin/User only).
    Requisition starts in DRAFT status.
    """
    db = request.state.db
    
    # Create requisition
    requisition = {
        "id": str(uuid.uuid4()),
        "tenant_id": current_user["tenant_id"],
        "created_by": current_user["id"],
        "title": requisition_data.title,
        "description": requisition_data.description,
        "department": requisition_data.department,
        "employment_type": requisition_data.employment_type.value,
        "work_location": requisition_data.work_location.value,
        "location_city": requisition_data.location_city,
        "location_state": requisition_data.location_state,
        "location_country": requisition_data.location_country,
        "required_skills": requisition_data.required_skills,
        "preferred_skills": requisition_data.preferred_skills,
        "experience_min": requisition_data.experience_min,
        "experience_max": requisition_data.experience_max,
        "education_requirements": requisition_data.education_requirements,
        "num_positions": requisition_data.num_positions,
        "salary_min": requisition_data.salary_min,
        "salary_max": requisition_data.salary_max,
        "salary_currency": requisition_data.salary_currency,
        "rate_card": requisition_data.rate_card,
        "priority": requisition_data.priority.value,
        "sla_days": requisition_data.sla_days,
        "additional_requirements": requisition_data.additional_requirements,
        "status": RequisitionStatus.DRAFT.value,
        "approved_by": None,
        "approved_at": None,
        "opened_at": None,
        "closed_at": None,
        "filled_count": 0,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    await db.requisitions.insert_one(requisition)
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": current_user["tenant_id"],
        "user_id": current_user["id"],
        "action": "requisition_created",
        "resource_type": "requisition",
        "resource_id": requisition["id"],
        "details": {"title": requisition["title"], "status": requisition["status"]},
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {
        "message": "Requisition created successfully",
        "requisition_id": requisition["id"],
        "status": requisition["status"]
    }

@router.get("/", response_model=list[RequisitionResponse])
async def list_requisitions(
    request: Request,
    current_user: dict = Depends(get_current_user),
    status_filter: Optional[str] = Query(None),
    skip: int = 0,
    limit: int = 100
):
    """
    List requisitions based on user role.
    Clients see their tenant's requisitions.
    Vendors see requisitions they have access to.
    """
    db = request.state.db
    
    # Build query based on role
    query = {"tenant_id": current_user["tenant_id"]}
    
    if status_filter:
        query["status"] = status_filter
    
    requisitions = await db.requisitions.find(query).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    
    # Enrich with creator names
    result = []
    for req in requisitions:
        creator = await db.users.find_one({"id": req["created_by"]})
        approver = await db.users.find_one({"id": req["approved_by"]}) if req.get("approved_by") else None
        
        req_response = RequisitionResponse(**req)
        req_response.created_by_name = f"{creator['first_name']} {creator['last_name']}" if creator else None
        req_response.approved_by_name = f"{approver['first_name']} {approver['last_name']}" if approver else None
        result.append(req_response)
    
    return result

@router.get("/{requisition_id}", response_model=RequisitionResponse)
async def get_requisition(
    request: Request,
    requisition_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get requisition details.
    """
    db = request.state.db
    
    requisition = await db.requisitions.find_one({"id": requisition_id})
    if not requisition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requisition not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        # Check if it's from their tenant (for clients)
        if requisition["tenant_id"] == current_user["tenant_id"]:
            pass  # Allow access
        else:
            # Check if vendor has access to this requisition
            tenant = await db.tenants.find_one({"id": current_user["tenant_id"]})
            if tenant and tenant["type"] == "staffing_vendor":
                assignment = await db.vendor_requisitions.find_one({
                    "requisition_id": requisition_id,
                    "vendor_id": current_user["tenant_id"]
                })
                if not assignment:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Cannot access requisitions not assigned to you"
                    )
            else:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Cannot access requisitions from other tenants"
                )
    
    # Enrich with names
    creator = await db.users.find_one({"id": requisition["created_by"]})
    approver = await db.users.find_one({"id": requisition["approved_by"]}) if requisition.get("approved_by") else None
    
    req_response = RequisitionResponse(**requisition)
    req_response.created_by_name = f"{creator['first_name']} {creator['last_name']}" if creator else None
    req_response.approved_by_name = f"{approver['first_name']} {approver['last_name']}" if approver else None
    
    return req_response

@router.put("/{requisition_id}", response_model=RequisitionResponse)
async def update_requisition(
    request: Request,
    requisition_id: str,
    requisition_data: RequisitionUpdate,
    current_user: dict = Depends(client_roles)
):
    """
    Update requisition.
    Only creator or admins can update.
    """
    db = request.state.db
    
    requisition = await db.requisitions.find_one({"id": requisition_id})
    if not requisition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requisition not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if requisition["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot update requisitions from other tenants"
            )
        
        # Only creator or client admin can update
        if current_user["role"] != UserRole.CLIENT_ADMIN.value and requisition["created_by"] != current_user["id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the creator or admin can update this requisition"
            )
    
    # Update only provided fields
    update_data = requisition_data.model_dump(exclude_unset=True)
    if update_data:
        # Convert enums to values
        if "employment_type" in update_data and update_data["employment_type"]:
            update_data["employment_type"] = update_data["employment_type"].value
        if "work_location" in update_data and update_data["work_location"]:
            update_data["work_location"] = update_data["work_location"].value
        if "priority" in update_data and update_data["priority"]:
            update_data["priority"] = update_data["priority"].value
        if "status" in update_data and update_data["status"]:
            update_data["status"] = update_data["status"].value
        
        update_data["updated_at"] = datetime.utcnow()
        
        await db.requisitions.update_one(
            {"id": requisition_id},
            {"$set": update_data}
        )
        
        # Create audit log
        audit_log = {
            "id": str(uuid.uuid4()),
            "tenant_id": current_user["tenant_id"],
            "user_id": current_user["id"],
            "action": "requisition_updated",
            "resource_type": "requisition",
            "resource_id": requisition_id,
            "details": {"updated_fields": list(update_data.keys())},
            "timestamp": datetime.utcnow()
        }
        await db.audit_logs.insert_one(audit_log)
    
    updated_requisition = await db.requisitions.find_one({"id": requisition_id})
    
    # Enrich with names
    creator = await db.users.find_one({"id": updated_requisition["created_by"]})
    approver = await db.users.find_one({"id": updated_requisition["approved_by"]}) if updated_requisition.get("approved_by") else None
    
    req_response = RequisitionResponse(**updated_requisition)
    req_response.created_by_name = f"{creator['first_name']} {creator['last_name']}" if creator else None
    req_response.approved_by_name = f"{approver['first_name']} {approver['last_name']}" if approver else None
    
    return req_response

@router.post("/{requisition_id}/submit-for-approval", response_model=dict)
async def submit_for_approval(
    request: Request,
    requisition_id: str,
    current_user: dict = Depends(client_roles)
):
    """
    Submit requisition for approval (changes status to PENDING_APPROVAL).
    """
    db = request.state.db
    
    requisition = await db.requisitions.find_one({"id": requisition_id})
    if not requisition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requisition not found"
        )
    
    # Check permissions
    if requisition["tenant_id"] != current_user["tenant_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot submit requisitions from other tenants"
        )
    
    if requisition["created_by"] != current_user["id"] and current_user["role"] != UserRole.CLIENT_ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the creator can submit for approval"
        )
    
    if requisition["status"] != RequisitionStatus.DRAFT.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only draft requisitions can be submitted for approval"
        )
    
    # Update status
    await db.requisitions.update_one(
        {"id": requisition_id},
        {"$set": {"status": RequisitionStatus.PENDING_APPROVAL.value, "updated_at": datetime.utcnow()}}
    )
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": current_user["tenant_id"],
        "user_id": current_user["id"],
        "action": "requisition_submitted_for_approval",
        "resource_type": "requisition",
        "resource_id": requisition_id,
        "details": {"previous_status": requisition["status"]},
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {"message": "Requisition submitted for approval"}

@router.post("/{requisition_id}/approve", response_model=dict)
async def approve_requisition(
    request: Request,
    requisition_id: str,
    current_user: dict = Depends(admin_roles)
):
    """
    Approve requisition (Client Admin only).
    Changes status to OPEN and records approver.
    """
    db = request.state.db
    
    requisition = await db.requisitions.find_one({"id": requisition_id})
    if not requisition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requisition not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if requisition["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot approve requisitions from other tenants"
            )
    
    if requisition["status"] != RequisitionStatus.PENDING_APPROVAL.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending requisitions can be approved"
        )
    
    now = datetime.utcnow()
    
    # Update status
    await db.requisitions.update_one(
        {"id": requisition_id},
        {
            "$set": {
                "status": RequisitionStatus.OPEN.value,
                "approved_by": current_user["id"],
                "approved_at": now,
                "opened_at": now,
                "updated_at": now
            }
        }
    )
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": current_user["tenant_id"],
        "user_id": current_user["id"],
        "action": "requisition_approved",
        "resource_type": "requisition",
        "resource_id": requisition_id,
        "details": {"previous_status": requisition["status"]},
        "timestamp": now
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {"message": "Requisition approved and opened"}

@router.post("/{requisition_id}/reject", response_model=dict)
async def reject_requisition(
    request: Request,
    requisition_id: str,
    reason: str,
    current_user: dict = Depends(admin_roles)
):
    """
    Reject requisition (Client Admin only).
    Changes status back to DRAFT.
    """
    db = request.state.db
    
    requisition = await db.requisitions.find_one({"id": requisition_id})
    if not requisition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requisition not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if requisition["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot reject requisitions from other tenants"
            )
    
    if requisition["status"] != RequisitionStatus.PENDING_APPROVAL.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending requisitions can be rejected"
        )
    
    # Update status
    await db.requisitions.update_one(
        {"id": requisition_id},
        {"$set": {"status": RequisitionStatus.DRAFT.value, "updated_at": datetime.utcnow()}}
    )
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": current_user["tenant_id"],
        "user_id": current_user["id"],
        "action": "requisition_rejected",
        "resource_type": "requisition",
        "resource_id": requisition_id,
        "details": {"reason": reason, "previous_status": requisition["status"]},
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {"message": "Requisition rejected", "reason": reason}

@router.post("/{requisition_id}/assign-vendors")
async def assign_vendors_to_requisition(
    request: Request,
    requisition_id: str,
    vendor_ids: list[str],
    current_user: dict = Depends(admin_roles)
):
    """
    Assign vendors to a requisition.
    Creates vendor-requisition assignments.
    """
    db = request.state.db
    
    requisition = await db.requisitions.find_one({"id": requisition_id})
    if not requisition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requisition not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if requisition["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot assign vendors to requisitions from other tenants"
            )
    
    # Verify all vendors exist
    for vendor_id in vendor_ids:
        vendor = await db.tenants.find_one({"id": vendor_id, "type": "staffing_vendor"})
        if not vendor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vendor with ID {vendor_id} not found"
            )
    
    # Clear existing assignments for this requisition
    await db.vendor_requisitions.delete_many({"requisition_id": requisition_id})
    
    # Create new assignments
    assignments = []
    for vendor_id in vendor_ids:
        assignment = {
            "id": str(uuid.uuid4()),
            "requisition_id": requisition_id,
            "vendor_id": vendor_id,
            "client_tenant_id": requisition["tenant_id"],
            "assigned_at": datetime.utcnow(),
            "assigned_by": current_user["id"]
        }
        assignments.append(assignment)
    
    if assignments:
        await db.vendor_requisitions.insert_many(assignments)
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": current_user["tenant_id"],
        "user_id": current_user["id"],
        "action": "vendors_assigned_to_requisition",
        "resource_type": "requisition",
        "resource_id": requisition_id,
        "details": {"vendor_ids": vendor_ids},
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {
        "message": f"Successfully assigned {len(vendor_ids)} vendor(s) to requisition",
        "vendor_ids": vendor_ids
    }

@router.get("/assigned-to-me")
async def get_assigned_requisitions(
    request: Request,
    current_user: dict = Depends(get_current_user),
    status_filter: Optional[str] = Query(None),
    skip: int = 0,
    limit: int = 100
):
    """
    Get requisitions assigned to the current vendor.
    For vendor users only.
    """
    db = request.state.db
    
    # Check if user is from a vendor tenant
    tenant = await db.tenants.find_one({"id": current_user["tenant_id"]})
    if not tenant or tenant["type"] != "staffing_vendor":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This endpoint is only for vendor users"
        )
    
    # Get all requisitions assigned to this vendor
    assignments = await db.vendor_requisitions.find(
        {"vendor_id": current_user["tenant_id"]}
    ).to_list(length=1000)
    
    requisition_ids = [a["requisition_id"] for a in assignments]
    
    if not requisition_ids:
        return []
    
    # Build query for requisitions
    query = {"id": {"$in": requisition_ids}}
    
    if status_filter:
        query["status"] = status_filter
    
    requisitions = await db.requisitions.find(query).sort("created_at", -1).skip(skip).limit(limit).to_list(length=limit)
    
    # Enrich with creator names
    result = []
    for req in requisitions:
        creator = await db.users.find_one({"id": req["created_by"]})
        approver = await db.users.find_one({"id": req["approved_by"]}) if req.get("approved_by") else None
        
        req_response = RequisitionResponse(**req)
        req_response.created_by_name = f"{creator['first_name']} {creator['last_name']}" if creator else None
        req_response.approved_by_name = f"{approver['first_name']} {approver['last_name']}" if approver else None
        result.append(req_response)
    
    return result

@router.delete("/{requisition_id}")
async def delete_requisition(
    request: Request,
    requisition_id: str,
    current_user: dict = Depends(admin_roles)
):
    """
    Close/cancel a requisition.
    """
    db = request.state.db
    
    requisition = await db.requisitions.find_one({"id": requisition_id})
    if not requisition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requisition not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if requisition["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot delete requisitions from other tenants"
            )
    
    # Update status to cancelled
    await db.requisitions.update_one(
        {"id": requisition_id},
        {"$set": {"status": RequisitionStatus.CANCELLED.value, "closed_at": datetime.utcnow(), "updated_at": datetime.utcnow()}}
    )
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": current_user["tenant_id"],
        "user_id": current_user["id"],
        "action": "requisition_cancelled",
        "resource_type": "requisition",
        "resource_id": requisition_id,
        "details": {"previous_status": requisition["status"]},
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {"message": "Requisition cancelled successfully"}
