# AI-Driven Staffing Platform

A comprehensive, enterprise-grade, AI-first SaaS platform for end-to-end staffing lifecycle management.

## 🚀 Project Overview

This platform revolutionizes staffing operations by providing:
- **Multi-tenant architecture** with white-label capability
- **Role-based access control** for 6 different user types
- **AI-powered features** (coming in Phase 2-4)
- **End-to-end workflow** from requisition to placement
- **Enterprise-grade security** and compliance

## 📋 Current Status: Phase 1 Complete ✅

### Phase 1 Deliverables (COMPLETED)
- ✅ Multi-tenant architecture with data isolation
- ✅ JWT-based authentication system
- ✅ Role-based access control (6 roles)
- ✅ User registration and login
- ✅ Tenant registration system
- ✅ Dashboard shells for all personas
- ✅ Responsive UI with Tailwind CSS
- ✅ API foundation with FastAPI
- ✅ MongoDB integration

## 🏗️ Architecture

### Tech Stack
- **Backend**: FastAPI (Python 3.11+)
- **Frontend**: React 18 + Tailwind CSS
- **Database**: MongoDB
- **Authentication**: JWT tokens
- **AI Integration**: Emergent LLM (coming in Phase 3)

### User Roles
1. **Super Admin** - Platform-wide administration
2. **Client Admin** - Enterprise client organization admin
3. **Client User** - Enterprise client hiring manager
4. **Vendor Admin** - Staffing vendor organization admin
5. **Vendor Recruiter** - Recruiter under vendor
6. **Candidate** - Job seeker

## 🚦 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- MongoDB running on localhost:27017

### Installation

1. **Backend Setup**
```bash
cd /app/backend
pip install -r requirements.txt
```

2. **Frontend Setup**
```bash
cd /app/frontend
yarn install
```

3. **Start Services**
```bash
sudo supervisorctl restart all
```

### Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8001
- **API Docs**: http://localhost:8001/docs

## 🔐 Authentication Flow

### 1. Register Organization (Tenant)
Navigate to `/register-tenant` to create a new organization with an admin account.

### 2. Login
Use the credentials to login at `/login`.

### 3. Role-Based Dashboards
After login, users are redirected to their role-specific dashboard:
- Super Admin → `/admin/dashboard`
- Client Admin/User → `/client/dashboard`
- Vendor Admin/Recruiter → `/vendor/dashboard`
- Candidate → `/candidate/dashboard`

## 📁 Project Structure

```
/app/
├── backend/
│   ├── server.py              # FastAPI application
│   ├── models.py              # Pydantic models
│   ├── auth_utils.py          # Authentication utilities
│   ├── routes/
│   │   ├── auth.py            # Auth endpoints
│   │   ├── tenants.py         # Tenant management
│   │   └── users.py           # User management
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── components/        # Reusable components
│   │   ├── pages/             # Page components
│   │   ├── services/          # API services
│   │   ├── context/           # React context
│   │   ├── App.js
│   │   └── index.js
│   ├── public/
│   ├── package.json
│   └── .env
├── ROADMAP.md                 # Complete 22-week roadmap
└── memory/
    └── PRD.md                 # Product Requirements Document
```

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/refresh` - Refresh access token
- `POST /api/auth/logout` - Logout user
- `GET /api/auth/me` - Get current user info

### Tenants
- `POST /api/tenants` - Create new tenant
- `GET /api/tenants/{id}` - Get tenant details
- `PUT /api/tenants/{id}` - Update tenant
- `GET /api/tenants/subdomain/{subdomain}` - Get tenant by subdomain

### Users
- `POST /api/users` - Create user
- `GET /api/users` - List users
- `GET /api/users/{id}` - Get user details
- `PUT /api/users/{id}` - Update user
- `DELETE /api/users/{id}` - Soft delete user

## 🗺️ Next Steps (Phase 2)

Phase 2 will implement:
- Requisition management system
- Candidate profile management
- Vendor management
- Basic application workflow
- Status tracking

See [ROADMAP.md](./ROADMAP.md) for the complete implementation plan.

## 🔒 Security Features

- JWT token-based authentication
- Password hashing with bcrypt
- Role-based access control (RBAC)
- Tenant data isolation
- Audit logging for all actions
- CORS protection
- Input validation

## 🧪 Testing

### Test User Accounts
After registering a tenant, you can:
1. Login with the admin account
2. Create additional users for testing different roles
3. Test role-based access control

### API Testing
Access the interactive API documentation at: `http://localhost:8001/docs`

## 📊 Database Schema

### Collections
- `tenants` - Organization/tenant information
- `users` - User accounts with roles
- `audit_logs` - Audit trail of all actions

(More collections will be added in Phase 2+)

## 🛠️ Development

### Backend Development
```bash
cd /app/backend
# Backend has hot-reload enabled
# Changes will be reflected automatically
```

### Frontend Development
```bash
cd /app/frontend
# Frontend has hot-reload enabled
# Changes will be reflected automatically
```

### Restart Services
```bash
sudo supervisorctl restart all
```

## 📝 Environment Variables

### Backend (.env)
- `MONGO_URL` - MongoDB connection string
- `JWT_SECRET_KEY` - Secret key for JWT tokens
- `JWT_ALGORITHM` - JWT algorithm (HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES` - Token expiration time
- `REFRESH_TOKEN_EXPIRE_DAYS` - Refresh token expiration

### Frontend (.env)
- `REACT_APP_BACKEND_URL` - Backend API URL

## 🤝 Contributing

This is an enterprise project. For contributions:
1. Follow the roadmap phases
2. Maintain code quality and testing
3. Update documentation
4. Follow security best practices

## 📄 License

Proprietary - All rights reserved

## 📞 Support

For support and questions, refer to:
- [ROADMAP.md](./ROADMAP.md) - Complete implementation roadmap
- [memory/PRD.md](./memory/PRD.md) - Product requirements

---

**Version**: 1.0.0 (Phase 1 Complete)  
**Last Updated**: January 2025
