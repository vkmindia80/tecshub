import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const DashboardLayout = ({ children, title }) => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const getRoleName = (role) => {
    const roleNames = {
      super_admin: 'Super Admin',
      client_admin: 'Client Admin',
      client_user: 'Client User',
      vendor_admin: 'Vendor Admin',
      vendor_recruiter: 'Vendor Recruiter',
      candidate: 'Candidate',
    };
    return roleNames[role] || role;
  };

  const getDashboardPath = () => {
    if (user?.role === 'super_admin') return '/admin/dashboard';
    if (user?.role?.includes('client')) return '/client/dashboard';
    if (user?.role?.includes('vendor')) return '/vendor/dashboard';
    if (user?.role === 'candidate') return '/candidate/dashboard';
    return '/';
  };

  const canAccessRecruitment = () => {
    return ['super_admin', 'client_admin', 'client_user', 'vendor_admin', 'vendor_recruiter'].includes(user?.role);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Navigation */}
      <nav className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center space-x-8">
              <h1 
                className="text-2xl font-bold text-primary-600 cursor-pointer"
                onClick={() => navigate(getDashboardPath())}
              >
                AI Staffing Platform
              </h1>
              {canAccessRecruitment() && (
                <div className="flex space-x-4">
                  <button
                    onClick={() => navigate('/requisitions')}
                    className="px-3 py-2 text-sm font-medium text-gray-700 hover:text-gray-900 hover:bg-gray-100 rounded-lg transition-colors"
                  >
                    Jobs
                  </button>
                  <button
                    onClick={() => navigate('/candidates')}
                    className="px-3 py-2 text-sm font-medium text-gray-700 hover:text-gray-900 hover:bg-gray-100 rounded-lg transition-colors"
                  >
                    Candidates
                  </button>
                  <button
                    onClick={() => navigate('/applications')}
                    className="px-3 py-2 text-sm font-medium text-gray-700 hover:text-gray-900 hover:bg-gray-100 rounded-lg transition-colors"
                  >
                    Applications
                  </button>
                </div>
              )}
            </div>
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <div className="text-sm">
                  <div className="font-medium text-gray-900">
                    {user?.first_name} {user?.last_name}
                  </div>
                  <div className="text-gray-500 text-xs">{getRoleName(user?.role)}</div>
                </div>
              </div>
              <button
                onClick={handleLogout}
                data-testid="logout-button"
                className="px-4 py-2 text-sm font-medium text-gray-700 hover:text-gray-900 hover:bg-gray-100 rounded-lg transition-colors"
              >
                Logout
              </button>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-6">
          <h2 className="text-3xl font-bold text-gray-900">{title}</h2>
        </div>
        {children}
      </main>
    </div>
  );
};

export default DashboardLayout;
