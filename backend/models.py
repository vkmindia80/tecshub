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

# Requisition Enums
class RequisitionStatus(str, Enum):
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    OPEN = "open"
    FILLED = "filled"
    CLOSED = "closed"
    CANCELLED = "cancelled"

class RequisitionPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class EmploymentType(str, Enum):
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    TEMPORARY = "temporary"
    CONTRACT_TO_HIRE = "contract_to_hire"

class WorkLocation(str, Enum):
    ONSITE = "onsite"
    REMOTE = "remote"
    HYBRID = "hybrid"

# Candidate Enums
class CandidateStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PLACED = "placed"
    WITHDRAWN = "withdrawn"
    BLACKLISTED = "blacklisted"

class ApplicationStatus(str, Enum):
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    SCREENING = "screening"
    SHORTLISTED = "shortlisted"
    INTERVIEW_SCHEDULED = "interview_scheduled"
    INTERVIEW_COMPLETED = "interview_completed"
    OFFER_EXTENDED = "offer_extended"
    OFFER_ACCEPTED = "offer_accepted"
    OFFER_REJECTED = "offer_rejected"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"

# Requisition Models
class RequisitionBase(BaseModel):
    title: str
    description: str
    department: Optional[str] = None
    employment_type: EmploymentType
    work_location: WorkLocation
    location_city: Optional[str] = None
    location_state: Optional[str] = None
    location_country: Optional[str] = None
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    experience_min: Optional[int] = None  # in years
    experience_max: Optional[int] = None  # in years
    education_requirements: Optional[str] = None
    num_positions: int = 1
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: str = "USD"
    rate_card: Optional[str] = None  # for contract positions
    priority: RequisitionPriority = RequisitionPriority.MEDIUM
    sla_days: Optional[int] = 30  # time to fill in days
    additional_requirements: Optional[str] = None

class RequisitionCreate(RequisitionBase):
    pass

class RequisitionUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    department: Optional[str] = None
    employment_type: Optional[EmploymentType] = None
    work_location: Optional[WorkLocation] = None
    location_city: Optional[str] = None
    location_state: Optional[str] = None
    location_country: Optional[str] = None
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    experience_min: Optional[int] = None
    experience_max: Optional[int] = None
    education_requirements: Optional[str] = None
    num_positions: Optional[int] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: Optional[str] = None
    rate_card: Optional[str] = None
    priority: Optional[RequisitionPriority] = None
    sla_days: Optional[int] = None
    additional_requirements: Optional[str] = None
    status: Optional[RequisitionStatus] = None

class Requisition(RequisitionBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tenant_id: str
    created_by: str  # user_id
    status: RequisitionStatus = RequisitionStatus.DRAFT
    approved_by: Optional[str] = None  # user_id
    approved_at: Optional[datetime] = None
    opened_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    filled_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "title": "Senior Software Engineer",
                "employment_type": "full_time",
                "work_location": "hybrid",
                "status": "open"
            }
        }

class RequisitionResponse(Requisition):
    created_by_name: Optional[str] = None
    approved_by_name: Optional[str] = None

# Candidate Models
class CandidateBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    location_city: Optional[str] = None
    location_state: Optional[str] = None
    location_country: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    current_title: Optional[str] = None
    current_company: Optional[str] = None
    total_experience: Optional[float] = None  # in years
    skills: List[str] = Field(default_factory=list)
    education: Optional[str] = None
    certifications: List[str] = Field(default_factory=list)
    expected_salary: Optional[float] = None
    salary_currency: str = "USD"
    availability: Optional[str] = None
    willing_to_relocate: bool = False
    work_authorization: Optional[str] = None
    notes: Optional[str] = None

class CandidateCreate(CandidateBase):
    pass

class CandidateUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    location_city: Optional[str] = None
    location_state: Optional[str] = None
    location_country: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    current_title: Optional[str] = None
    current_company: Optional[str] = None
    total_experience: Optional[float] = None
    skills: Optional[List[str]] = None
    education: Optional[str] = None
    certifications: Optional[List[str]] = None
    expected_salary: Optional[float] = None
    salary_currency: Optional[str] = None
    availability: Optional[str] = None
    willing_to_relocate: Optional[bool] = None
    work_authorization: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[CandidateStatus] = None

class Candidate(CandidateBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tenant_id: str
    created_by: str  # user_id (recruiter or vendor who added)
    status: CandidateStatus = CandidateStatus.ACTIVE
    resume_filename: Optional[str] = None
    resume_content: Optional[str] = None  # Base64 encoded resume
    resume_content_type: Optional[str] = None
    resume_uploaded_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440001",
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@email.com",
                "status": "active"
            }
        }

class CandidateResponse(BaseModel):
    id: str
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    location_city: Optional[str] = None
    location_state: Optional[str] = None
    location_country: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    current_title: Optional[str] = None
    current_company: Optional[str] = None
    total_experience: Optional[float] = None
    skills: List[str] = Field(default_factory=list)
    education: Optional[str] = None
    certifications: List[str] = Field(default_factory=list)
    expected_salary: Optional[float] = None
    salary_currency: str = "USD"
    availability: Optional[str] = None
    willing_to_relocate: bool = False
    work_authorization: Optional[str] = None
    notes: Optional[str] = None
    tenant_id: str
    created_by: str
    status: CandidateStatus
    resume_filename: Optional[str] = None
    resume_uploaded_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    has_resume: bool = False

# Application Models (linking candidates to requisitions)
class ApplicationBase(BaseModel):
    requisition_id: str
    candidate_id: str
    submitted_by: str  # user_id (vendor recruiter or internal recruiter)
    cover_letter: Optional[str] = None
    notes: Optional[str] = None

class ApplicationCreate(ApplicationBase):
    pass

class ApplicationUpdate(BaseModel):
    status: Optional[ApplicationStatus] = None
    cover_letter: Optional[str] = None
    notes: Optional[str] = None
    rejection_reason: Optional[str] = None

class Application(ApplicationBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tenant_id: str
    status: ApplicationStatus = ApplicationStatus.SUBMITTED
    rejection_reason: Optional[str] = None
    reviewed_by: Optional[str] = None  # user_id
    reviewed_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ApplicationResponse(Application):
    candidate_name: Optional[str] = None
    candidate_email: Optional[str] = None
    requisition_title: Optional[str] = None
    submitted_by_name: Optional[str] = None
