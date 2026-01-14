import React, { useState, useEffect } from 'react';
import { matchCandidates } from '../services/aiService';
import DashboardLayout from '../components/DashboardLayout';
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

const AICandidateMatching = () => {
  const [requisitions, setRequisitions] = useState([]);
  const [selectedRequisition, setSelectedRequisition] = useState('');
  const [topN, setTopN] = useState(10);
  const [loading, setLoading] = useState(false);
  const [matches, setMatches] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchRequisitions();
  }, []);

  const fetchRequisitions = async () => {
    try {
      const token = localStorage.getItem('access_token');
      const response = await axios.get(`${API_BASE_URL}/api/requisitions`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      setRequisitions(response.data);
    } catch (err) {
      console.error('Failed to fetch requisitions:', err);
    }
  };

  const handleMatch = async () => {
    if (!selectedRequisition) {
      setError('Please select a requisition');
      return;
    }

    setLoading(true);
    setError(null);
    setMatches([]);

    try {
      const result = await matchCandidates(selectedRequisition, topN);
      
      if (result.success) {
        setMatches(result.matches);
      } else {
        setError(result.message || 'Failed to match candidates');
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to match candidates');
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-green-600 bg-green-100';
    if (score >= 60) return 'text-yellow-600 bg-yellow-100';
    return 'text-red-600 bg-red-100';
  };

  const getRelevanceColor = (relevance) => {
    if (relevance === 'high') return 'text-green-600';
    if (relevance === 'medium') return 'text-yellow-600';
    return 'text-red-600';
  };

  return (
    <DashboardLayout>
      <div className="max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900" data-testid="ai-matching-title">
            AI Candidate Matching
          </h1>
          <p className="mt-2 text-gray-600">
            Use AI to find the best matching candidates for your job requisitions
          </p>
        </div>

        {/* Selection Area */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Select Requisition
              </label>
              <select
                value={selectedRequisition}
                onChange={(e) => setSelectedRequisition(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                data-testid="requisition-select"
              >
                <option value="">-- Select a requisition --</option>
                {requisitions.map((req) => (
                  <option key={req.id} value={req.id}>
                    {req.title} ({req.status})
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Number of Matches
              </label>
              <input
                type="number"
                min="1"
                max="50"
                value={topN}
                onChange={(e) => setTopN(parseInt(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                data-testid="top-n-input"
              />
            </div>
          </div>

          <button
            onClick={handleMatch}
            disabled={loading || !selectedRequisition}
            className="mt-4 w-full bg-blue-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
            data-testid="match-candidates-button"
          >
            {loading ? 'Matching Candidates...' : 'Match Candidates with AI'}
          </button>
        </div>

        {/* Error Display */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6" data-testid="error-message">
            <p className="text-red-800">{error}</p>
          </div>
        )}

        {/* Matches Display */}
        {matches.length > 0 && (
          <div className="space-y-4" data-testid="matches-container">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">
              Top {matches.length} Matching Candidates
            </h2>

            {matches.map((match, index) => (
              <div
                key={match.candidate_id || index}
                className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow"
                data-testid={`match-card-${index}`}
              >
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3">
                      <span className="text-2xl font-bold text-gray-400">#{index + 1}</span>
                      <h3 className="text-xl font-semibold text-gray-900">
                        Candidate ID: {match.candidate_id}
                      </h3>
                    </div>
                  </div>
                  <div className={`px-4 py-2 rounded-full font-bold ${getScoreColor(match.match_score)}`}>
                    {match.match_score}% Match
                  </div>
                </div>

                {/* Match Explanation */}
                <div className="mb-4">
                  <p className="text-gray-700">{match.match_explanation}</p>
                </div>

                {/* Experience Relevance */}
                {match.experience_relevance && (
                  <div className="mb-4">
                    <span className="text-sm font-medium text-gray-600">Experience Relevance: </span>
                    <span className={`text-sm font-semibold uppercase ${getRelevanceColor(match.experience_relevance)}`}>
                      {match.experience_relevance}
                    </span>
                  </div>
                )}

                {/* Skills Match */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                  <div>
                    <h4 className="text-sm font-semibold text-gray-700 mb-2">
                      ✅ Matching Skills
                    </h4>
                    <div className="flex flex-wrap gap-2">
                      {match.matching_skills && match.matching_skills.length > 0 ? (
                        match.matching_skills.map((skill, idx) => (
                          <span
                            key={idx}
                            className="px-2 py-1 bg-green-100 text-green-800 rounded-full text-xs"
                          >
                            {skill}
                          </span>
                        ))
                      ) : (
                        <span className="text-sm text-gray-500">No matching skills listed</span>
                      )}
                    </div>
                  </div>

                  <div>
                    <h4 className="text-sm font-semibold text-gray-700 mb-2">
                      ❌ Missing Skills
                    </h4>
                    <div className="flex flex-wrap gap-2">
                      {match.missing_skills && match.missing_skills.length > 0 ? (
                        match.missing_skills.map((skill, idx) => (
                          <span
                            key={idx}
                            className="px-2 py-1 bg-red-100 text-red-800 rounded-full text-xs"
                          >
                            {skill}
                          </span>
                        ))
                      ) : (
                        <span className="text-sm text-gray-500">No missing skills</span>
                      )}
                    </div>
                  </div>
                </div>

                {/* Strengths */}
                {match.strengths && match.strengths.length > 0 && (
                  <div className="mb-4">
                    <h4 className="text-sm font-semibold text-gray-700 mb-2">💪 Strengths</h4>
                    <ul className="list-disc list-inside space-y-1">
                      {match.strengths.map((strength, idx) => (
                        <li key={idx} className="text-sm text-gray-700">{strength}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Concerns */}
                {match.concerns && match.concerns.length > 0 && (
                  <div>
                    <h4 className="text-sm font-semibold text-gray-700 mb-2">⚠️ Concerns</h4>
                    <ul className="list-disc list-inside space-y-1">
                      {match.concerns.map((concern, idx) => (
                        <li key={idx} className="text-sm text-gray-700">{concern}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        {!loading && matches.length === 0 && selectedRequisition && (
          <div className="bg-gray-50 border border-gray-200 rounded-lg p-8 text-center">
            <p className="text-gray-600">No matches found. Try selecting a different requisition.</p>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
};

export default AICandidateMatching;
