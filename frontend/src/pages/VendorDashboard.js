import React from 'react';
import DashboardLayout from '../components/DashboardLayout';
import { useAuth } from '../context/AuthContext';

const VendorDashboard = () => {
  const { user } = useAuth();

  return (
    <DashboardLayout title="Vendor Dashboard">
      <div className="space-y-6" data-testid="vendor-dashboard">
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-xl font-semibold text-gray-900 mb-4">Welcome, {user?.first_name}!</h3>
          <p className="text-gray-600">Manage your candidate submissions and track performance.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl font-bold text-primary-600 mb-2">0</div>
            <div className="text-gray-600">Assigned Jobs</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl font-bold text-secondary-600 mb-2">0</div>
            <div className="text-gray-600">Candidates Submitted</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl font-bold text-purple-600 mb-2">0</div>
            <div className="text-gray-600">Active Recruiters</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl font-bold text-green-600 mb-2">0</div>
            <div className="text-gray-600">Placements</div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <button className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left">
              <div className="font-medium text-gray-900">View Job Openings</div>
              <div className="text-sm text-gray-500 mt-1">Browse available positions</div>
            </button>
            <button className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left">
              <div className="font-medium text-gray-900">Submit Candidate</div>
              <div className="text-sm text-gray-500 mt-1">Submit a new candidate</div>
            </button>
            <button className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left">
              <div className="font-medium text-gray-900">Performance Metrics</div>
              <div className="text-sm text-gray-500 mt-1">View your performance</div>
            </button>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
};

export default VendorDashboard;
