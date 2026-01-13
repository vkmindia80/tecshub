import React from 'react';
import DashboardLayout from '../components/DashboardLayout';
import { useAuth } from '../context/AuthContext';

const CandidateDashboard = () => {
  const { user } = useAuth();

  return (
    <DashboardLayout title="Candidate Dashboard">
      <div className="space-y-6" data-testid="candidate-dashboard">
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-xl font-semibold text-gray-900 mb-4">Welcome, {user?.first_name}!</h3>
          <p className="text-gray-600">Track your applications and improve your profile.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl font-bold text-primary-600 mb-2">0</div>
            <div className="text-gray-600">Applications</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl font-bold text-secondary-600 mb-2">0</div>
            <div className="text-gray-600">Interviews</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl font-bold text-purple-600 mb-2">0</div>
            <div className="text-gray-600">Offers</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl font-bold text-green-600 mb-2">0%</div>
            <div className="text-gray-600">Profile Strength</div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <button className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left">
              <div className="font-medium text-gray-900">Browse Jobs</div>
              <div className="text-sm text-gray-500 mt-1">Find your next opportunity</div>
            </button>
            <button className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left">
              <div className="font-medium text-gray-900">Update Profile</div>
              <div className="text-sm text-gray-500 mt-1">Keep your profile current</div>
            </button>
            <button className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left">
              <div className="font-medium text-gray-900">AI Resume Review</div>
              <div className="text-sm text-gray-500 mt-1">Get AI-powered feedback</div>
            </button>
          </div>
        </div>

        <div className="bg-gradient-to-r from-primary-500 to-secondary-500 rounded-lg shadow p-6 text-white">
          <h3 className="text-lg font-semibold mb-2">🚀 AI-Powered Career Assistant</h3>
          <p className="mb-4">Get personalized job recommendations and resume improvements using AI.</p>
          <button className="bg-white text-primary-600 px-4 py-2 rounded-lg font-medium hover:bg-gray-100 transition-colors">
            Try AI Assistant
          </button>
        </div>
      </div>
    </DashboardLayout>
  );
};

export default CandidateDashboard;
