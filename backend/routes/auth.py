from fastapi import APIRouter, HTTPException, status, Request, Depends
from models import LoginRequest, RegisterRequest, Token, UserResponse, User, UserRole
from auth_utils import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    get_current_user,
    decode_token
)
from datetime import datetime
import uuid

router = APIRouter()

@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register(request: Request, user_data: RegisterRequest):
    """
    Register a new user.
    For candidates, tenant_subdomain is optional (default tenant).
    For other roles, tenant_subdomain is required.
    """
    db = request.state.db
    
    # Check if user already exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Get tenant
    tenant = None
    if user_data.tenant_subdomain:
        tenant = await db.tenants.find_one({"subdomain": user_data.tenant_subdomain})
        if not tenant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant not found"
            )
    else:
        # For candidates without tenant, use default tenant or create one
        if user_data.role != UserRole.CANDIDATE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Tenant subdomain is required for this role"
            )
        # Get or create default tenant
        tenant = await db.tenants.find_one({"subdomain": "default"})
        if not tenant:
            # Create default tenant
            default_tenant = {
                "id": str(uuid.uuid4()),
                "name": "Default Tenant",
                "type": "enterprise_client",
                "subdomain": "default",
                "contact_email": "admin@platform.com",
                "status": "active",
                "primary_color": "#3B82F6",
                "secondary_color": "#10B981",
                "max_users": 10000,
                "settings": {},
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            await db.tenants.insert_one(default_tenant)
            tenant = default_tenant
    
    # Create user
    user = {
        "id": str(uuid.uuid4()),
        "email": user_data.email,
        "first_name": user_data.first_name,
        "last_name": user_data.last_name,
        "role": user_data.role.value,
        "tenant_id": tenant["id"],
        "hashed_password": get_password_hash(user_data.password),
        "phone": None,
        "profile_image": None,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "last_login": None
    }
    
    await db.users.insert_one(user)
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": tenant["id"],
        "user_id": user["id"],
        "action": "user_registered",
        "resource_type": "user",
        "resource_id": user["id"],
        "details": {"email": user["email"], "role": user["role"]},
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {
        "message": "User registered successfully",
        "user_id": user["id"],
        "email": user["email"]
    }

@router.post("/login", response_model=dict)
async def login(request: Request, credentials: LoginRequest):
    """
    Login user and return access and refresh tokens.
    """
    db = request.state.db
    
    # Find user by email
    user = await db.users.find_one({"email": credentials.email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Verify password
    if not verify_password(credentials.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Check if user is active
    if not user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    # Check tenant if provided
    if credentials.tenant_subdomain:
        tenant = await db.tenants.find_one({"id": user["tenant_id"]})
        if not tenant or tenant["subdomain"] != credentials.tenant_subdomain:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid tenant"
            )
    
    # Update last login
    await db.users.update_one(
        {"id": user["id"]},
        {"$set": {"last_login": datetime.utcnow()}}
    )
    
    # Create tokens
    token_data = {
        "sub": user["id"],
        "tenant_id": user["tenant_id"],
        "role": user["role"]
    }
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    
    # Get tenant info
    tenant = await db.tenants.find_one({"id": user["tenant_id"]})
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": user["tenant_id"],
        "user_id": user["id"],
        "action": "user_login",
        "resource_type": "user",
        "resource_id": user["id"],
        "details": {"email": user["email"]},
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "email": user["email"],
            "first_name": user["first_name"],
            "last_name": user["last_name"],
            "role": user["role"],
            "tenant_id": user["tenant_id"],
            "tenant_name": tenant["name"] if tenant else None,
            "tenant_subdomain": tenant["subdomain"] if tenant else None
        }
    }

@router.post("/refresh", response_model=Token)
async def refresh_token(request: Request, refresh_token: str):
    """
    Refresh access token using refresh token.
    """
    try:
        token_data = decode_token(refresh_token)
        
        # Verify user still exists and is active
        db = request.state.db
        user = await db.users.find_one({"id": token_data.user_id})
        if not user or not user.get("is_active", True):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        # Create new tokens
        new_token_data = {
            "sub": user["id"],
            "tenant_id": user["tenant_id"],
            "role": user["role"]
        }
        new_access_token = create_access_token(new_token_data)
        new_refresh_token = create_refresh_token(new_token_data)
        
        return Token(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer"
        )
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

@router.post("/logout")
async def logout(request: Request, current_user: dict = Depends(get_current_user)):
    """
    Logout user (client should delete tokens).
    """
    db = request.state.db
    
    # Create audit log
    audit_log = {
        "id": str(uuid.uuid4()),
        "tenant_id": current_user["tenant_id"],
        "user_id": current_user["id"],
        "action": "user_logout",
        "resource_type": "user",
        "resource_id": current_user["id"],
        "details": {"email": current_user["email"]},
        "timestamp": datetime.utcnow()
    }
    await db.audit_logs.insert_one(audit_log)
    
    return {"message": "Logged out successfully"}

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """
    Get current user information.
    """
    return UserResponse(
        id=current_user["id"],
        email=current_user["email"],
        first_name=current_user["first_name"],
        last_name=current_user["last_name"],
        role=current_user["role"],
        tenant_id=current_user["tenant_id"],
        phone=current_user.get("phone"),
        profile_image=current_user.get("profile_image"),
        is_active=current_user["is_active"],
        created_at=current_user["created_at"],
        last_login=current_user.get("last_login")
    )
