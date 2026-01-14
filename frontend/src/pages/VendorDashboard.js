import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import DashboardLayout from '../components/DashboardLayout';
import { useAuth } from '../context/AuthContext';
import { vendorService, applicationService } from '../services/api';

const VendorDashboard = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [stats, setStats] = useState({
    assignedJobs: 0,
    submittedCandidates: 0,
    placements: 0,
  });
  const [assignedRequisitions, setAssignedRequisitions] = useState([]);
  const [recentApplications, setRecentApplications] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      const [requisitions, applications] = await Promise.all([
        vendorService.getAssignedRequisitions('open'),
        applicationService.getApplications(),
      ]);
      
      setAssignedRequisitions(requisitions.slice(0, 5));
      setRecentApplications(applications.slice(0, 5));
      
      const placements = applications.filter(a => 
        a.status === 'offer_accepted' || a.status === 'placed'
      ).length;
      
      setStats({
        assignedJobs: requisitions.length,
        submittedCandidates: applications.length,
        placements: placements,
      });
    } catch (err) {
      console.error('Failed to load dashboard data:', err);
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadgeClass = (status) => {
    const classes = {
      submitted: 'bg-blue-100 text-blue-800',
      under_review: 'bg-yellow-100 text-yellow-800',
      screening: 'bg-purple-100 text-purple-800',
      shortlisted: 'bg-indigo-100 text-indigo-800',
      interview_scheduled: 'bg-cyan-100 text-cyan-800',
      offer_extended: 'bg-green-100 text-green-800',
      offer_accepted: 'bg-green-200 text-green-900',
      rejected: 'bg-red-100 text-red-800',
    };
    return classes[status] || 'bg-gray-100 text-gray-800';
  };

  return (
    <DashboardLayout title="Vendor Dashboard">
      <div className="space-y-6" data-testid="vendor-dashboard">
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-xl font-semibold text-gray-900 mb-4">Welcome, {user?.first_name}!</h3>
          <p className="text-gray-600">Manage your candidate submissions and track performance.</p>
        </div>

        {/* Statistics */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl font-bold text-primary-600 mb-2">{stats.assignedJobs}</div>
            <div className="text-gray-600">Assigned Jobs</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl font-bold text-secondary-600 mb-2">{stats.submittedCandidates}</div>
            <div className="text-gray-600">Candidates Submitted</div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl font-bold text-green-600 mb-2">{stats.placements}</div>
            <div className="text-gray-600">Placements</div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <button 
              onClick={() => navigate('/requisitions')}
              className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left"
              data-testid="view-jobs-btn"
            >
              <div className="font-medium text-gray-900">View Job Openings</div>
              <div className="text-sm text-gray-500 mt-1">Browse available positions</div>
            </button>
            <button 
              onClick={() => navigate('/submit-candidate')}
              className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left"
              data-testid="submit-candidate-btn"
            >
              <div className="font-medium text-gray-900">Submit Candidate</div>
              <div className="text-sm text-gray-500 mt-1">Submit a new candidate</div>
            </button>
            <button 
              onClick={() => navigate('/applications')}
              className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left"
              data-testid="view-applications-btn"
            >
              <div className="font-medium text-gray-900">My Submissions</div>
              <div className="text-sm text-gray-500 mt-1">View your submissions</div>
            </button>
          </div>
        </div>

        {/* AI Features Section */}
        <div className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-lg shadow-lg p-6 border-2 border-blue-200">
          <div className="flex items-center mb-4">
            <span className="text-3xl mr-3">🤖</span>
            <h3 className="text-lg font-semibold text-gray-900">AI-Powered Recruiter Tools</h3>
            <span className="ml-2 px-2 py-1 bg-blue-600 text-white text-xs font-semibold rounded-full">NEW</span>
          </div>
          <p className="text-gray-700 mb-4">Streamline candidate sourcing with AI assistance</p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <button 
              onClick={() => navigate('/ai/resume-parser')}
              className="p-4 bg-white border-2 border-blue-200 rounded-lg hover:border-blue-500 hover:shadow-md transition-all text-left"
            >
              <div className="flex items-center mb-2">
                <span className="text-2xl mr-2">📄</span>
                <div className="font-medium text-gray-900">AI Resume Parser</div>
              </div>
              <div className="text-sm text-gray-600">Auto-extract candidate information from resumes</div>
            </button>
            <button 
              onClick={() => navigate('/ai/candidate-matching')}
              className="p-4 bg-white border-2 border-blue-200 rounded-lg hover:border-blue-500 hover:shadow-md transition-all text-left"
            >
              <div className="flex items-center mb-2">
                <span className="text-2xl mr-2">🎯</span>
                <div className="font-medium text-gray-900">Smart Candidate Matching</div>
              </div>
              <div className="text-sm text-gray-600">Find perfect candidates for your jobs</div>
            </button>
          </div>
        </div>

        {/* Assigned Jobs */}
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Assigned Job Openings</h3>
            <button
              onClick={() => navigate('/requisitions')}
              className="text-sm text-blue-600 hover:text-blue-800"
            >
              View All →
            </button>
          </div>
          {loading ? (
            <div className="text-center py-8">
              <div className="inline-block animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600"></div>
            </div>
          ) : assignedRequisitions.length === 0 ? (
            <p className="text-gray-500 text-center py-8">No jobs assigned yet</p>
          ) : (
            <div className="space-y-3">
              {assignedRequisitions.map((req) => (
                <div
                  key={req.id}
                  className="p-4 border border-gray-200 rounded-lg hover:border-blue-500 transition-colors cursor-pointer"
                  onClick={() => navigate(`/requisitions/${req.id}`)}
                >
                  <div className="flex justify-between items-start">
                    <div>
                      <h4 className="font-medium text-gray-900">{req.title}</h4>
                      <p className="text-sm text-gray-500 mt-1">
                        {req.location_city || 'Remote'} • {req.employment_type.replace('_', ' ')}
                      </p>
                    </div>
                    <span className="px-2 py-1 text-xs font-semibold rounded-full bg-green-100 text-green-800">
                      {req.status.toUpperCase()}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Recent Submissions */}
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Recent Submissions</h3>
            <button
              onClick={() => navigate('/applications')}
              className="text-sm text-blue-600 hover:text-blue-800"
            >
              View All →
            </button>
          </div>
          {loading ? (
            <div className="text-center py-8">
              <div className="inline-block animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600"></div>
            </div>
          ) : recentApplications.length === 0 ? (
            <p className="text-gray-500 text-center py-8">No submissions yet</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Candidate</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Job</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {recentApplications.map((app) => (
                    <tr key={app.id} className="hover:bg-gray-50">
                      <td className="px-4 py-3 text-sm text-gray-900">{app.candidate_name}</td>
                      <td className="px-4 py-3 text-sm text-gray-600">{app.requisition_title}</td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${getStatusBadgeClass(app.status)}`}>
                          {app.status.replace(/_/g, ' ').toUpperCase()}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-500">
                        {new Date(app.created_at).toLocaleDateString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
};

export default VendorDashboard;
