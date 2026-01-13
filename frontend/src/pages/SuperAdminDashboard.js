import React from 'react';
import DashboardLayout from '../components/DashboardLayout';
import { useAuth } from '../context/AuthContext';

const SuperAdminDashboard = () => {
  const { user } = useAuth();

  return (
    <DashboardLayout title="Super Admin Dashboard">
      <div className="space-y-6" data-testid="super-admin-dashboard">
        {/* Welcome Card */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-xl font-semibold text-gray-900 mb-4">Welcome, {user?.first_name}!</h3>
          <p className="text-gray-600">You have super admin access to the platform.</p>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-gradient-to-br from-primary-500 to-primary-600 rounded-lg shadow p-6 text-white">
            <div className="text-3xl font-bold mb-2">0</div>
            <div className="text-primary-100">Total Tenants</div>
          </div>
          <div className="bg-gradient-to-br from-secondary-500 to-secondary-600 rounded-lg shadow p-6 text-white">
            <div className="text-3xl font-bold mb-2">0</div>
            <div className="text-secondary-100">Total Users</div>
          </div>
          <div className="bg-gradient-to-br from-purple-500 to-purple-600 rounded-lg shadow p-6 text-white">
            <div className="text-3xl font-bold mb-2">0</div>
            <div className="text-purple-100">Active Requisitions</div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <button className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left">
              <div className="font-medium text-gray-900">Manage Tenants</div>
              <div className="text-sm text-gray-500 mt-1">View and manage all organizations</div>
            </button>
            <button className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left">
              <div className="font-medium text-gray-900">System Settings</div>
              <div className="text-sm text-gray-500 mt-1">Configure platform settings</div>
            </button>
            <button className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left">
              <div className="font-medium text-gray-900">View Analytics</div>
              <div className="text-sm text-gray-500 mt-1">Platform-wide analytics</div>
            </button>
          </div>
        </div>

        {/* Recent Activity */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h3>
          <div className="text-gray-500 text-center py-8">
            No recent activity to display
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
};

export default SuperAdminDashboard;
