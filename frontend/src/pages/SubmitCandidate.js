import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import DashboardLayout from '../components/DashboardLayout';
import { applicationService, candidateService, requisitionService } from '../services/api';

const SubmitCandidate = () => {
  const navigate = useNavigate();
  const { requisitionId } = useParams();
  const [candidates, setCandidates] = useState([]);
  const [requisitions, setRequisitions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [formData, setFormData] = useState({
    requisition_id: requisitionId || '',
    candidate_id: '',
    cover_letter: '',
    notes: '',
  });
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [candidatesData, requisitionsData] = await Promise.all([
        candidateService.getCandidates(),
        requisitionService.getRequisitions('open'),
      ]);
      setCandidates(candidatesData);
      setRequisitions(requisitionsData);
      setError('');
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!formData.requisition_id || !formData.candidate_id) {
      setError('Please select both a job and a candidate');
      return;
    }

    try {
      setSubmitting(true);
      setError('');
      await applicationService.submitApplication(formData);
      setSuccess('Candidate submitted successfully!');
      setTimeout(() => {
        navigate('/applications');
      }, 2000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to submit candidate');
    } finally {
      setSubmitting(false);
    }
  };

  const filteredCandidates = candidates.filter((c) =>
    searchTerm
      ? c.first_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        c.last_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        c.email.toLowerCase().includes(searchTerm.toLowerCase())
      : true
  );

  return (
    <DashboardLayout title="Submit Candidate">
      <div className="max-w-4xl mx-auto space-y-6" data-testid="submit-candidate-page">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Submit Candidate to Job</h2>
          <p className="text-gray-600 mt-1">Select a candidate and job requisition to submit an application</p>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
            {error}
          </div>
        )}

        {success && (
          <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-lg">
            {success}
          </div>
        )}

        {loading ? (
          <div className="text-center py-12">
            <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
            <p className="mt-2 text-gray-600">Loading...</p>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="bg-white rounded-lg shadow p-6 space-y-6">
            {/* Job Requisition Selection */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Job Requisition *
              </label>
              <select
                value={formData.requisition_id}
                onChange={(e) => setFormData({ ...formData, requisition_id: e.target.value })}
                required
                disabled={requisitionId}
                className="w-full border border-gray-300 rounded-lg px-3 py-2 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                data-testid="requisition-select"
              >
                <option value="">Select a job...</option>
                {requisitions.map((req) => (
                  <option key={req.id} value={req.id}>
                    {req.title} - {req.location_city || 'Remote'} ({req.employment_type.replace('_', ' ')})
                  </option>
                ))}
              </select>
            </div>

            {/* Candidate Selection */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Candidate *
              </label>
              <input
                type="text"
                placeholder="Search candidates by name or email..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full border border-gray-300 rounded-lg px-3 py-2 mb-2 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              />
              <select
                value={formData.candidate_id}
                onChange={(e) => setFormData({ ...formData, candidate_id: e.target.value })}
                required
                size="8"
                className="w-full border border-gray-300 rounded-lg px-3 py-2 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                data-testid="candidate-select"
              >
                <option value="">Select a candidate...</option>
                {filteredCandidates.map((candidate) => (
                  <option key={candidate.id} value={candidate.id}>
                    {candidate.first_name} {candidate.last_name} - {candidate.email}
                    {candidate.current_title && ` | ${candidate.current_title}`}
                  </option>
                ))}
              </select>
              <p className="text-sm text-gray-500 mt-1">
                {filteredCandidates.length} candidate(s) available
              </p>
            </div>

            {/* Cover Letter */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Cover Letter / Introduction
              </label>
              <textarea
                value={formData.cover_letter}
                onChange={(e) => setFormData({ ...formData, cover_letter: e.target.value })}
                rows="4"
                placeholder="Write a brief introduction or cover letter for this candidate..."
                className="w-full border border-gray-300 rounded-lg px-3 py-2 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                data-testid="cover-letter-input"
              />
            </div>

            {/* Notes */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Internal Notes
              </label>
              <textarea
                value={formData.notes}
                onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                rows="3"
                placeholder="Add any internal notes about this submission..."
                className="w-full border border-gray-300 rounded-lg px-3 py-2 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                data-testid="notes-input"
              />
            </div>

            {/* Actions */}
            <div className="flex justify-end gap-3 pt-4 border-t">
              <button
                type="button"
                onClick={() => navigate(-1)}
                className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={submitting}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
                data-testid="submit-btn"
              >
                {submitting ? 'Submitting...' : 'Submit Candidate'}
              </button>
            </div>
          </form>
        )}
      </div>
    </DashboardLayout>
  );
};

export default SubmitCandidate;
