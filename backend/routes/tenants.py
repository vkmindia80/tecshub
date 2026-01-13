from fastapi import APIRouter, HTTPException, status, Request, Depends
from models import TenantCreate, Tenant, TenantUpdate, UserRole
from auth_utils import get_current_user, RoleChecker, get_password_hash
from datetime import datetime
import uuid

router = APIRouter()

# Only super admins can manage tenants
super_admin_only = RoleChecker([UserRole.SUPER_ADMIN])

@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_tenant(request: Request, tenant_data: TenantCreate):
    """
    Create a new tenant with admin user.
    This is a public endpoint for tenant registration.
    """
    db = request.state.db
    
    # Check if subdomain already exists
    existing_tenant = await db.tenants.find_one({"subdomain": tenant_data.subdomain})
    if existing_tenant:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subdomain already taken"
        )
    
    # Check if domain already exists (if provided)
    if tenant_data.domain:
        existing_domain = await db.tenants.find_one({"domain": tenant_data.domain})
        if existing_domain:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Domain already registered"
            )
    
    # Check if admin email already exists
    existing_user = await db.users.find_one({"email": tenant_data.admin_email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Admin email already registered"
        )
    
    # Create tenant
    tenant = {
        "id": str(uuid.uuid4()),
        "name": tenant_data.name,
        "type": tenant_data.type.value,
        "domain": tenant_data.domain,
        "subdomain": tenant_data.subdomain,
        "logo_url": tenant_data.logo_url,
        "primary_color": tenant_data.primary_color,
        "secondary_color": tenant_data.secondary_color,
        "contact_email": tenant_data.contact_email,
        "contact_phone": tenant_data.contact_phone,
        "address": tenant_data.address,
        "status": tenant_data.status.value,
        "max_users": tenant_data.max_users,
        "settings": tenant_data.settings,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    await db.tenants.insert_one(tenant)
    
    # Determine admin role based on tenant type
    if tenant_data.type == "enterprise_client":
        admin_role = UserRole.CLIENT_ADMIN
    elif tenant_data.type == "staffing_vendor":
        admin_role = UserRole.VENDOR_ADMIN
    else:
        admin_role = UserRole.CLIENT_ADMIN
    
    # Create admin user
    admin_user = {
        "id": str(uuid.uuid4()),
        "email": tenant_data.admin_email,
        "first_name": tenant_data.admin_first_name,
        "last_name": tenant_data.admin_last_name,
        "role": admin_role.value,
        "tenant_id": tenant["id"],
        "hashed_password": get_password_hash(tenant_data.admin_password),
        "phone": None,
        "profile_image": None,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "last_login": None
    }
    
    await db.users.insert_one(admin_user)
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": tenant["id"],
        "user_id": admin_user["id"],
        "action": "tenant_created",
        "resource_type": "tenant",
        "resource_id": tenant["id"],
        "details": {"tenant_name": tenant["name"], "subdomain": tenant["subdomain"]},
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {
        "message": "Tenant created successfully",
        "tenant_id": tenant["id"],
        "subdomain": tenant["subdomain"],
        "admin_user_id": admin_user["id"]
    }

@router.get("/{tenant_id}", response_model=Tenant)
async def get_tenant(request: Request, tenant_id: str, current_user: dict = Depends(get_current_user)):
    """
    Get tenant details.
    Users can only view their own tenant unless they are super admin.
    """
    db = request.state.db
    
    # Check permissions
    if current_user["role"] != UserRole.SUPER_ADMIN.value and current_user["tenant_id"] != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot access other tenant's information"
        )
    
    tenant = await db.tenants.find_one({"id": tenant_id})
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    return Tenant(**tenant)

@router.get("/", response_model=list[Tenant])
async def list_tenants(request: Request, current_user: dict = Depends(super_admin_only)):
    """
    List all tenants (super admin only).
    """
    db = request.state.db
    tenants = await db.tenants.find().to_list(length=1000)
    return [Tenant(**tenant) for tenant in tenants]

@router.put("/{tenant_id}", response_model=Tenant)
async def update_tenant(
    request: Request,
    tenant_id: str,
    tenant_data: TenantUpdate,
    current_user: dict = Depends(get_current_user)
):
    """
    Update tenant information.
    Only tenant admins or super admins can update.
    """
    db = request.state.db
    
    # Check permissions
    if current_user["role"] not in [UserRole.SUPER_ADMIN.value, UserRole.CLIENT_ADMIN.value, UserRole.VENDOR_ADMIN.value]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    if current_user["role"] != UserRole.SUPER_ADMIN.value and current_user["tenant_id"] != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot update other tenant's information"
        )
    
    tenant = await db.tenants.find_one({"id": tenant_id})
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    # Update only provided fields
    update_data = tenant_data.model_dump(exclude_unset=True)
    if update_data:
        update_data["updated_at"] = datetime.utcnow()
        await db.tenants.update_one(
            {"id": tenant_id},
            {"$set": update_data}
        )
        
        # Create audit log
        audit_log = {
            "id": str(uuid.uuid4()),
            "tenant_id": tenant_id,
            "user_id": current_user["id"],
            "action": "tenant_updated",
            "resource_type": "tenant",
            "resource_id": tenant_id,
            "details": {"updated_fields": list(update_data.keys())},
            "timestamp": datetime.utcnow()
        }
        await db.audit_logs.insert_one(audit_log)
    
    updated_tenant = await db.tenants.find_one({"id": tenant_id})
    return Tenant(**updated_tenant)

@router.get("/subdomain/{subdomain}", response_model=dict)
async def get_tenant_by_subdomain(request: Request, subdomain: str):
    """
    Get tenant configuration by subdomain (public endpoint for login page branding).
    """
    db = request.state.db
    tenant = await db.tenants.find_one({"subdomain": subdomain})
    
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    # Return only public information
    return {
        "id": tenant["id"],
        "name": tenant["name"],
        "subdomain": tenant["subdomain"],
        "logo_url": tenant.get("logo_url"),
        "primary_color": tenant.get("primary_color", "#3B82F6"),
        "secondary_color": tenant.get("secondary_color", "#10B981")
    }
