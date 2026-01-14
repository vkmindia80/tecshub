import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import DashboardLayout from '../components/DashboardLayout';
import { requisitionService } from '../services/api';
import { useAuth } from '../context/AuthContext';

const RequisitionDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [requisition, setRequisition] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [actionLoading, setActionLoading] = useState(false);
  const [showRejectModal, setShowRejectModal] = useState(false);
  const [rejectReason, setRejectReason] = useState('');

  const fetchRequisition = async () => {
    try {
      setLoading(true);
      const data = await requisitionService.getRequisition(id);
      setRequisition(data);
      setError('');
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load requisition');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRequisition();
  }, [id]);

  const handleSubmitForApproval = async () => {
    if (!window.confirm('Submit this requisition for approval?')) return;
    
    setActionLoading(true);
    try {
      await requisitionService.submitForApproval(id);
      fetchRequisition();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to submit for approval');
    } finally {
      setActionLoading(false);
    }
  };

  const handleApprove = async () => {
    if (!window.confirm('Approve this requisition? It will be opened for submissions.')) return;
    
    setActionLoading(true);
    try {
      await requisitionService.approveRequisition(id);
      fetchRequisition();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to approve requisition');
    } finally {
      setActionLoading(false);
    }
  };

  const handleReject = async () => {
    if (!rejectReason.trim()) {
      alert('Please provide a reason for rejection');
      return;
    }
    
    setActionLoading(true);
    try {
      await requisitionService.rejectRequisition(id, rejectReason);
      setShowRejectModal(false);
      setRejectReason('');
      fetchRequisition();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to reject requisition');
    } finally {
      setActionLoading(false);
    }
  };

  const getStatusBadgeClass = (status) => {
    const classes = {
      draft: 'bg-gray-100 text-gray-800',
      pending_approval: 'bg-yellow-100 text-yellow-800',
      approved: 'bg-green-100 text-green-800',
      open: 'bg-blue-100 text-blue-800',
      filled: 'bg-purple-100 text-purple-800',
      closed: 'bg-gray-100 text-gray-800',
      cancelled: 'bg-red-100 text-red-800',
    };
    return classes[status] || 'bg-gray-100 text-gray-800';
  };

  const isClientAdmin = user?.role === 'client_admin';
  const canApprove = isClientAdmin && requisition?.status === 'pending_approval';
  const canSubmit = requisition?.status === 'draft' && requisition?.created_by === user?.id;

  if (loading) {
    return (
      <DashboardLayout title="Loading...">
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          <p className="mt-2 text-gray-600">Loading requisition...</p>
        </div>
      </DashboardLayout>
    );
  }

  if (error || !requisition) {
    return (
      <DashboardLayout title="Error">
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
          {error || 'Requisition not found'}
        </div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout title={requisition.title}>
      <div className="space-y-6" data-testid="requisition-detail">
        {/* Header */}
        <div className="flex justify-between items-start">
          <div>
            <button
              onClick={() => navigate('/requisitions')}
              className="text-blue-600 hover:text-blue-800 mb-2"
            >
              ← Back to Requisitions
            </button>
            <h2 className="text-2xl font-bold text-gray-900">{requisition.title}</h2>
            <div className="flex gap-2 mt-2">
              <span className={`px-3 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${getStatusBadgeClass(requisition.status)}`}>
                {requisition.status.replace('_', ' ').toUpperCase()}
              </span>
              <span className="px-3 py-1 inline-flex text-xs leading-5 font-semibold rounded-full bg-gray-100 text-gray-800">
                {requisition.priority.toUpperCase()} PRIORITY
              </span>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex gap-2">
            {canSubmit && (
              <button
                onClick={handleSubmitForApproval}
                disabled={actionLoading}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
                data-testid="submit-for-approval-btn"
              >
                Submit for Approval
              </button>
            )}
            {canApprove && (
              <>
                <button
                  onClick={handleApprove}
                  disabled={actionLoading}
                  className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50"
                  data-testid="approve-btn"
                >
                  Approve
                </button>
                <button
                  onClick={() => setShowRejectModal(true)}
                  disabled={actionLoading}
                  className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 disabled:opacity-50"
                  data-testid="reject-btn"
                >
                  Reject
                </button>
              </>
            )}
          </div>
        </div>

        {/* Basic Information */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Basic Information</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="text-sm text-gray-500">Department</label>
              <p className="text-gray-900">{requisition.department || 'N/A'}</p>
            </div>
            <div>
              <label className="text-sm text-gray-500">Employment Type</label>
              <p className="text-gray-900">{requisition.employment_type.replace('_', ' ')}</p>
            </div>
            <div>
              <label className="text-sm text-gray-500">Work Location</label>
              <p className="text-gray-900">{requisition.work_location}</p>
            </div>
            <div>
              <label className="text-sm text-gray-500">Location</label>
              <p className="text-gray-900">
                {[requisition.location_city, requisition.location_state, requisition.location_country]
                  .filter(Boolean)
                  .join(', ') || 'N/A'}
              </p>
            </div>
            <div>
              <label className="text-sm text-gray-500">Number of Positions</label>
              <p className="text-gray-900">{requisition.num_positions}</p>
            </div>
            <div>
              <label className="text-sm text-gray-500">Filled</label>
              <p className="text-gray-900">{requisition.filled_count} / {requisition.num_positions}</p>
            </div>
            <div>
              <label className="text-sm text-gray-500">SLA (Days to Fill)</label>
              <p className="text-gray-900">{requisition.sla_days || 'N/A'}</p>
            </div>
            <div>
              <label className="text-sm text-gray-500">Created By</label>
              <p className="text-gray-900">{requisition.created_by_name || 'Unknown'}</p>
            </div>
          </div>
        </div>

        {/* Job Description */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Job Description</h3>
          <p className="text-gray-700 whitespace-pre-wrap">{requisition.description}</p>
        </div>

        {/* Skills & Requirements */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Skills & Requirements</h3>
          <div className="space-y-4">
            <div>
              <label className="text-sm text-gray-500 font-medium">Required Skills</label>
              <div className="flex flex-wrap gap-2 mt-2">
                {requisition.required_skills && requisition.required_skills.length > 0 ? (
                  requisition.required_skills.map((skill, idx) => (
                    <span key={idx} className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm">
                      {skill}
                    </span>
                  ))
                ) : (
                  <p className="text-gray-500">None specified</p>
                )}
              </div>
            </div>
            <div>
              <label className="text-sm text-gray-500 font-medium">Preferred Skills</label>
              <div className="flex flex-wrap gap-2 mt-2">
                {requisition.preferred_skills && requisition.preferred_skills.length > 0 ? (
                  requisition.preferred_skills.map((skill, idx) => (
                    <span key={idx} className="px-3 py-1 bg-gray-100 text-gray-800 rounded-full text-sm">
                      {skill}
                    </span>
                  ))
                ) : (
                  <p className="text-gray-500">None specified</p>
                )}
              </div>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="text-sm text-gray-500">Experience Required</label>
                <p className="text-gray-900">
                  {requisition.experience_min || 0} - {requisition.experience_max || '∞'} years
                </p>
              </div>
              <div>
                <label className="text-sm text-gray-500">Education Requirements</label>
                <p className="text-gray-900">{requisition.education_requirements || 'N/A'}</p>
              </div>
            </div>
          </div>
        </div>

        {/* Compensation */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Compensation</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="text-sm text-gray-500">Salary Range</label>
              <p className="text-gray-900">
                {requisition.salary_min && requisition.salary_max
                  ? `${requisition.salary_currency} ${requisition.salary_min.toLocaleString()} - ${requisition.salary_max.toLocaleString()}`
                  : 'Not specified'}
              </p>
            </div>
            <div>
              <label className="text-sm text-gray-500">Rate Card</label>
              <p className="text-gray-900">{requisition.rate_card || 'N/A'}</p>
            </div>
          </div>
        </div>

        {/* Approval Information */}
        {requisition.approved_by && (
          <div className="bg-green-50 border border-green-200 rounded-lg p-6">
            <h3 className="text-lg font-semibold text-green-900 mb-2">Approval Information</h3>
            <p className="text-green-700">
              Approved by {requisition.approved_by_name || 'Unknown'} on{' '}
              {new Date(requisition.approved_at).toLocaleString()}
            </p>
          </div>
        )}

        {/* Reject Modal */}
        {showRejectModal && (
          <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
            <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Reject Requisition</h3>
              <textarea
                value={rejectReason}
                onChange={(e) => setRejectReason(e.target.value)}
                placeholder="Enter reason for rejection..."
                rows="4"
                className="w-full border border-gray-300 rounded-md p-2 focus:ring-2 focus:ring-red-500"
                data-testid="reject-reason-input"
              />
              <div className="flex justify-end gap-2 mt-4">
                <button
                  onClick={() => {
                    setShowRejectModal(false);
                    setRejectReason('');
                  }}
                  className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50"
                >
                  Cancel
                </button>
                <button
                  onClick={handleReject}
                  disabled={actionLoading}
                  className="px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 disabled:opacity-50"
                  data-testid="confirm-reject-btn"
                >
                  {actionLoading ? 'Rejecting...' : 'Reject'}
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
};

export default RequisitionDetail;
