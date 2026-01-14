import React from 'react';
import { useNavigate } from 'react-router-dom';
import DashboardLayout from '../components/DashboardLayout';
import { useAuth } from '../context/AuthContext';

const ClientDashboard = () => {
  const { user } = useAuth();
  const navigate = useNavigate();

  return (
    <DashboardLayout title="Enterprise Client Dashboard">
      <div className="space-y-6" data-testid="client-dashboard">
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-xl font-semibold text-gray-900 mb-4">Welcome, {user?.first_name}!</h3>
          <p className="text-gray-600">Manage your hiring requisitions and candidate pipeline.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl font-bold text-primary-600 mb-2">0</div>
            <div className="text-gray-600">Open Requisitions</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl font-bold text-secondary-600 mb-2">0</div>
            <div className="text-gray-600">Candidates in Pipeline</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl font-bold text-purple-600 mb-2">0</div>
            <div className="text-gray-600">Interviews Scheduled</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl font-bold text-green-600 mb-2">0</div>
            <div className="text-gray-600">Offers Extended</div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <button 
              onClick={() => navigate('/requisitions')}
              className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left"
            >
              <div className="font-medium text-gray-900">Create Requisition</div>
              <div className="text-sm text-gray-500 mt-1">Post a new job opening</div>
            </button>
            <button 
              onClick={() => navigate('/candidates')}
              className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left"
            >
              <div className="font-medium text-gray-900">Review Candidates</div>
              <div className="text-sm text-gray-500 mt-1">View submitted candidates</div>
            </button>
            <button 
              onClick={() => navigate('/applications')}
              className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left"
            >
              <div className="font-medium text-gray-900">View Applications</div>
              <div className="text-sm text-gray-500 mt-1">Track candidate applications</div>
            </button>
          </div>
        </div>

        {/* AI Features Section */}
        <div className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-lg shadow-lg p-6 border-2 border-blue-200">
          <div className="flex items-center mb-4">
            <span className="text-3xl mr-3">🤖</span>
            <h3 className="text-lg font-semibold text-gray-900">AI-Powered Features</h3>
            <span className="ml-2 px-2 py-1 bg-blue-600 text-white text-xs font-semibold rounded-full">NEW</span>
          </div>
          <p className="text-gray-700 mb-4">Leverage AI to streamline your hiring process</p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <button 
              onClick={() => navigate('/ai/resume-parser')}
              className="p-4 bg-white border-2 border-blue-200 rounded-lg hover:border-blue-500 hover:shadow-md transition-all text-left"
            >
              <div className="flex items-center mb-2">
                <span className="text-2xl mr-2">📄</span>
                <div className="font-medium text-gray-900">AI Resume Parser</div>
              </div>
              <div className="text-sm text-gray-600">Automatically extract candidate info from resumes</div>
            </button>
            <button 
              onClick={() => navigate('/ai/candidate-matching')}
              className="p-4 bg-white border-2 border-blue-200 rounded-lg hover:border-blue-500 hover:shadow-md transition-all text-left"
            >
              <div className="flex items-center mb-2">
                <span className="text-2xl mr-2">🎯</span>
                <div className="font-medium text-gray-900">Smart Candidate Matching</div>
              </div>
              <div className="text-sm text-gray-600">Find best-fit candidates using AI matching</div>
            </button>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
};

export default ClientDashboard;
