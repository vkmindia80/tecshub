from fastapi import APIRouter, HTTPException, status, Request, Depends
from models import UserCreate, UserUpdate, UserResponse, UserRole
from auth_utils import get_current_user, RoleChecker, get_password_hash
from datetime import datetime
import uuid

router = APIRouter()

@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_user(
    request: Request,
    user_data: UserCreate,
    current_user: dict = Depends(get_current_user)
):
    """
    Create a new user within a tenant.
    Only admins can create users.
    """
    db = request.state.db
    
    # Check permissions
    if current_user["role"] not in [UserRole.SUPER_ADMIN.value, UserRole.CLIENT_ADMIN.value, UserRole.VENDOR_ADMIN.value]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to create users"
        )
    
    # Check if creating user in same tenant (unless super admin)
    if current_user["role"] != UserRole.SUPER_ADMIN.value and current_user["tenant_id"] != user_data.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot create users in other tenants"
        )
    
    # Check if user already exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Verify tenant exists
    tenant = await db.tenants.find_one({"id": user_data.tenant_id})
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    # Create user
    user = {
        "id": str(uuid.uuid4()),
        "email": user_data.email,
        "first_name": user_data.first_name,
        "last_name": user_data.last_name,
        "role": user_data.role.value,
        "tenant_id": user_data.tenant_id,
        "hashed_password": get_password_hash(user_data.password),
        "phone": user_data.phone,
        "profile_image": user_data.profile_image,
        "is_active": user_data.is_active,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "last_login": None
    }
    
    await db.users.insert_one(user)
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": user_data.tenant_id,
        "user_id": current_user["id"],
        "action": "user_created",
        "resource_type": "user",
        "resource_id": user["id"],
        "details": {"email": user["email"], "role": user["role"]},
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {
        "message": "User created successfully",
        "user_id": user["id"],
        "email": user["email"]
    }

@router.get("/", response_model=list[UserResponse])
async def list_users(
    request: Request,
    current_user: dict = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100
):
    """
    List users in the tenant.
    """
    db = request.state.db
    
    # Build query based on role
    query = {}
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        query["tenant_id"] = current_user["tenant_id"]
    
    users = await db.users.find(query).skip(skip).limit(limit).to_list(length=limit)
    
    return [UserResponse(
        id=user["id"],
        email=user["email"],
        first_name=user["first_name"],
        last_name=user["last_name"],
        role=user["role"],
        tenant_id=user["tenant_id"],
        phone=user.get("phone"),
        profile_image=user.get("profile_image"),
        is_active=user["is_active"],
        created_at=user["created_at"],
        last_login=user.get("last_login")
    ) for user in users]

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    request: Request,
    user_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get user details.
    """
    db = request.state.db
    
    user = await db.users.find_one({"id": user_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value:
        if user["tenant_id"] != current_user["tenant_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot access users from other tenants"
            )
    
    return UserResponse(
        id=user["id"],
        email=user["email"],
        first_name=user["first_name"],
        last_name=user["last_name"],
        role=user["role"],
        tenant_id=user["tenant_id"],
        phone=user.get("phone"),
        profile_image=user.get("profile_image"),
        is_active=user["is_active"],
        created_at=user["created_at"],
        last_login=user.get("last_login")
    )

@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    request: Request,
    user_id: str,
    user_data: UserUpdate,
    current_user: dict = Depends(get_current_user)
):
    """
    Update user information.
    """
    db = request.state.db
    
    user = await db.users.find_one({"id": user_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check permissions
    is_self = current_user["id"] == user_id
    is_admin = current_user["role"] in [UserRole.SUPER_ADMIN.value, UserRole.CLIENT_ADMIN.value, UserRole.VENDOR_ADMIN.value]
    same_tenant = current_user["tenant_id"] == user["tenant_id"]
    
    if not is_self and not (is_admin and (same_tenant or current_user["role"] == UserRole.SUPER_ADMIN.value)):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to update this user"
        )
    
    # Update only provided fields
    update_data = user_data.model_dump(exclude_unset=True)
    if update_data:
        update_data["updated_at"] = datetime.utcnow()
        await db.users.update_one(
            {"id": user_id},
            {"$set": update_data}
        )
        
        # Create audit log
        audit_log = {
            "id": str(uuid.uuid4()),
            "tenant_id": user["tenant_id"],
            "user_id": current_user["id"],
            "action": "user_updated",
            "resource_type": "user",
            "resource_id": user_id,
            "details": {"updated_fields": list(update_data.keys())},
            "timestamp": datetime.utcnow()
        }
        await db.audit_logs.insert_one(audit_log)
    
    updated_user = await db.users.find_one({"id": user_id})
    return UserResponse(
        id=updated_user["id"],
        email=updated_user["email"],
        first_name=updated_user["first_name"],
        last_name=updated_user["last_name"],
        role=updated_user["role"],
        tenant_id=updated_user["tenant_id"],
        phone=updated_user.get("phone"),
        profile_image=updated_user.get("profile_image"),
        is_active=updated_user["is_active"],
        created_at=updated_user["created_at"],
        last_login=updated_user.get("last_login")
    )

@router.delete("/{user_id}")
async def delete_user(
    request: Request,
    user_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Soft delete user (set is_active to False).
    """
    db = request.state.db
    
    user = await db.users.find_one({"id": user_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check permissions
    if current_user["role"] not in [UserRole.SUPER_ADMIN.value, UserRole.CLIENT_ADMIN.value, UserRole.VENDOR_ADMIN.value]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to delete users"
        )
    
    if current_user["role"] != UserRole.SUPER_ADMIN.value and current_user["tenant_id"] != user["tenant_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot delete users from other tenants"
        )
    
    # Soft delete
    await db.users.update_one(
        {"id": user_id},
        {"$set": {"is_active": False, "updated_at": datetime.utcnow()}}
    )
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": user["tenant_id"],
        "user_id": current_user["id"],
        "action": "user_deleted",
        "resource_type": "user",
        "resource_id": user_id,
        "details": {"email": user["email"]},
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {"message": "User deleted successfully"}
