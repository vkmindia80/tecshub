from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
import uuid

# Enums
class UserRole(str, Enum):
    SUPER_ADMIN = "super_admin"
    CLIENT_ADMIN = "client_admin"
    CLIENT_USER = "client_user"
    VENDOR_ADMIN = "vendor_admin"
    VENDOR_RECRUITER = "vendor_recruiter"
    CANDIDATE = "candidate"

class TenantStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    TRIAL = "trial"

class TenantType(str, Enum):
    ENTERPRISE_CLIENT = "enterprise_client"
    STAFFING_VENDOR = "staffing_vendor"
    HYBRID = "hybrid"

# Base Models
class TenantBase(BaseModel):
    name: str
    type: TenantType
    domain: Optional[str] = None
    subdomain: str
    logo_url: Optional[str] = None
    primary_color: str = "#3B82F6"
    secondary_color: str = "#10B981"
    contact_email: EmailStr
    contact_phone: Optional[str] = None
    address: Optional[str] = None
    status: TenantStatus = TenantStatus.TRIAL
    max_users: int = 50
    settings: Dict[str, Any] = Field(default_factory=dict)

class TenantCreate(TenantBase):
    admin_email: EmailStr
    admin_password: str
    admin_first_name: str
    admin_last_name: str

class TenantUpdate(BaseModel):
    name: Optional[str] = None
    logo_url: Optional[str] = None
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None
    address: Optional[str] = None
    status: Optional[TenantStatus] = None
    max_users: Optional[int] = None
    settings: Optional[Dict[str, Any]] = None

class Tenant(TenantBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "name": "Acme Corporation",
                "type": "enterprise_client",
                "subdomain": "acme",
                "contact_email": "admin@acme.com",
                "status": "active"
            }
        }

# User Models
class UserBase(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str
    role: UserRole
    phone: Optional[str] = None
    profile_image: Optional[str] = None
    is_active: bool = True

class UserCreate(UserBase):
    password: str
    tenant_id: str

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    profile_image: Optional[str] = None
    is_active: Optional[bool] = None

class User(UserBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tenant_id: str
    hashed_password: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440001",
                "email": "john.doe@acme.com",
                "first_name": "John",
                "last_name": "Doe",
                "role": "client_admin",
                "tenant_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }

class UserInDB(User):
    pass

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    first_name: str
    last_name: str
    role: UserRole
    tenant_id: str
    phone: Optional[str] = None
    profile_image: Optional[str] = None
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None

# Auth Models
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    user_id: Optional[str] = None
    tenant_id: Optional[str] = None
    role: Optional[str] = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    tenant_subdomain: Optional[str] = None

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    role: UserRole = UserRole.CANDIDATE
    tenant_subdomain: Optional[str] = None

# Audit Log
class AuditLog(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tenant_id: str
    user_id: str
    action: str
    resource_type: str
    resource_id: Optional[str] = None
    details: Dict[str, Any] = Field(default_factory=dict)
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
