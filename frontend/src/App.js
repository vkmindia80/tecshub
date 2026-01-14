import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import Login from './pages/Login';
import Register from './pages/Register';
import RegisterTenant from './pages/RegisterTenant';
import SuperAdminDashboard from './pages/SuperAdminDashboard';
import ClientDashboard from './pages/ClientDashboard';
import VendorDashboard from './pages/VendorDashboard';
import CandidateDashboard from './pages/CandidateDashboard';
import Requisitions from './pages/Requisitions';
import RequisitionDetail from './pages/RequisitionDetail';
import Candidates from './pages/Candidates';
import Applications from './pages/Applications';
import SubmitCandidate from './pages/SubmitCandidate';
import AIResumeParser from './pages/AIResumeParser';
import AICandidateMatching from './pages/AICandidateMatching';
import './App.css';

function App() {
  return (
    <AuthProvider>
      <Router>
        <Routes>
          {/* Public Routes */}
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/register-tenant" element={<RegisterTenant />} />

          {/* Protected Routes */}
          <Route
            path="/admin/dashboard"
            element={
              <ProtectedRoute allowedRoles={['super_admin']}>
                <SuperAdminDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/client/dashboard"
            element={
              <ProtectedRoute allowedRoles={['client_admin', 'client_user']}>
                <ClientDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/vendor/dashboard"
            element={
              <ProtectedRoute allowedRoles={['vendor_admin', 'vendor_recruiter']}>
                <VendorDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/candidate/dashboard"
            element={
              <ProtectedRoute allowedRoles={['candidate']}>
                <CandidateDashboard />
              </ProtectedRoute>
            }
          />

          {/* Requisitions */}
          <Route
            path="/requisitions"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'client_admin', 'client_user', 'vendor_admin', 'vendor_recruiter']}>
                <Requisitions />
              </ProtectedRoute>
            }
          />
          <Route
            path="/requisitions/:id"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'client_admin', 'client_user', 'vendor_admin', 'vendor_recruiter']}>
                <RequisitionDetail />
              </ProtectedRoute>
            }
          />

          {/* Candidates */}
          <Route
            path="/candidates"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'client_admin', 'client_user', 'vendor_admin', 'vendor_recruiter']}>
                <Candidates />
              </ProtectedRoute>
            }
          />

          {/* Applications */}
          <Route
            path="/applications"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'client_admin', 'client_user', 'vendor_admin', 'vendor_recruiter']}>
                <Applications />
              </ProtectedRoute>
            }
          />
          <Route
            path="/submit-candidate"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'client_admin', 'client_user', 'vendor_admin', 'vendor_recruiter']}>
                <SubmitCandidate />
              </ProtectedRoute>
            }
          />
          <Route
            path="/submit-candidate/:requisitionId"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'client_admin', 'client_user', 'vendor_admin', 'vendor_recruiter']}>
                <SubmitCandidate />
              </ProtectedRoute>
            }
          />

          {/* AI Features */}
          <Route
            path="/ai/resume-parser"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'client_admin', 'client_user', 'vendor_admin', 'vendor_recruiter']}>
                <AIResumeParser />
              </ProtectedRoute>
            }
          />
          <Route
            path="/ai/candidate-matching"
            element={
              <ProtectedRoute allowedRoles={['super_admin', 'client_admin', 'client_user', 'vendor_admin', 'vendor_recruiter']}>
                <AICandidateMatching />
              </ProtectedRoute>
            }
          />

          {/* Default Route */}
          <Route path="/" element={<Navigate to="/login" replace />} />
          
          {/* 404 */}
          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;
