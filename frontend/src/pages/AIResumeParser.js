import React, { useState } from 'react';
import { parseResume } from '../services/aiService';
import DashboardLayout from '../components/DashboardLayout';

const AIResumeParser = () => {
  const [file, setFile] = useState(null);
  const [resumeText, setResumeText] = useState('');
  const [loading, setLoading] = useState(false);
  const [parsedData, setParsedData] = useState(null);
  const [error, setError] = useState(null);
  const [useFile, setUseFile] = useState(true);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      const fileType = selectedFile.name.toLowerCase();
      if (fileType.endsWith('.pdf') || fileType.endsWith('.docx') || fileType.endsWith('.txt')) {
        setFile(selectedFile);
        setError(null);
      } else {
        setError('Please upload a PDF, DOCX, or TXT file');
        setFile(null);
      }
    }
  };

  const handleParse = async () => {
    if (!file && !resumeText) {
      setError('Please upload a file or enter resume text');
      return;
    }

    setLoading(true);
    setError(null);
    setParsedData(null);

    try {
      const result = await parseResume(useFile ? null : resumeText, useFile ? file : null);
      
      if (result.success) {
        setParsedData(result.data);
      } else {
        setError(result.message || 'Failed to parse resume');
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to parse resume');
    } finally {
      setLoading(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="max-w-6xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900" data-testid="ai-resume-parser-title">
            AI Resume Parser
          </h1>
          <p className="mt-2 text-gray-600">
            Upload a resume or paste text to extract structured information using AI
          </p>
        </div>

        {/* Upload Method Toggle */}
        <div className="mb-6">
          <div className="flex space-x-4">
            <button
              onClick={() => setUseFile(true)}
              className={`px-4 py-2 rounded-lg font-medium ${
                useFile
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
              data-testid="upload-file-tab"
            >
              Upload File
            </button>
            <button
              onClick={() => setUseFile(false)}
              className={`px-4 py-2 rounded-lg font-medium ${
                !useFile
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
              data-testid="paste-text-tab"
            >
              Paste Text
            </button>
          </div>
        </div>

        {/* Upload Area */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          {useFile ? (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Upload Resume (PDF, DOCX, or TXT)
              </label>
              <input
                type="file"
                accept=".pdf,.docx,.txt"
                onChange={handleFileChange}
                className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
                data-testid="resume-file-input"
              />
              {file && (
                <p className="mt-2 text-sm text-gray-600" data-testid="selected-file-name">
                  Selected: {file.name}
                </p>
              )}
            </div>
          ) : (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Paste Resume Text
              </label>
              <textarea
                value={resumeText}
                onChange={(e) => setResumeText(e.target.value)}
                rows={10}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Paste the complete resume text here..."
                data-testid="resume-text-input"
              />
            </div>
          )}

          <button
            onClick={handleParse}
            disabled={loading || (!file && !resumeText)}
            className="mt-4 w-full bg-blue-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
            data-testid="parse-resume-button"
          >
            {loading ? 'Parsing Resume...' : 'Parse Resume with AI'}
          </button>
        </div>

        {/* Error Display */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6" data-testid="error-message">
            <p className="text-red-800">{error}</p>
          </div>
        )}

        {/* Parsed Data Display */}
        {parsedData && (
          <div className="bg-white rounded-lg shadow-md p-6" data-testid="parsed-data-container">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">Parsed Information</h2>
            
            {/* Personal Information */}
            <div className="mb-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-3">Personal Information</h3>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-gray-600">Name</p>
                  <p className="font-medium" data-testid="parsed-name">{parsedData.name || 'N/A'}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Email</p>
                  <p className="font-medium" data-testid="parsed-email">{parsedData.email || 'N/A'}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Phone</p>
                  <p className="font-medium">{parsedData.phone || 'N/A'}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Location</p>
                  <p className="font-medium">{parsedData.location || 'N/A'}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">LinkedIn</p>
                  <p className="font-medium text-blue-600 truncate">
                    {parsedData.linkedin_url || 'N/A'}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Experience</p>
                  <p className="font-medium">{parsedData.total_experience || 0} years</p>
                </div>
              </div>
            </div>

            {/* Current Position */}
            {parsedData.current_title && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold text-gray-800 mb-3">Current Position</h3>
                <p className="font-medium">{parsedData.current_title}</p>
                <p className="text-gray-600">{parsedData.current_company}</p>
              </div>
            )}

            {/* Skills */}
            {parsedData.skills && parsedData.skills.length > 0 && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold text-gray-800 mb-3">Skills</h3>
                <div className="flex flex-wrap gap-2" data-testid="parsed-skills">
                  {parsedData.skills.map((skill, index) => (
                    <span
                      key={index}
                      className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm"
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Experience */}
            {parsedData.experience && parsedData.experience.length > 0 && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold text-gray-800 mb-3">Work Experience</h3>
                <div className="space-y-4">
                  {parsedData.experience.map((exp, index) => (
                    <div key={index} className="border-l-4 border-blue-500 pl-4">
                      <p className="font-semibold">{exp.title}</p>
                      <p className="text-gray-600">{exp.company}</p>
                      <p className="text-sm text-gray-500">
                        {exp.start_date} - {exp.end_date}
                      </p>
                      {exp.description && (
                        <p className="mt-2 text-sm text-gray-700">{exp.description}</p>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Education */}
            {parsedData.education && parsedData.education.length > 0 && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold text-gray-800 mb-3">Education</h3>
                <div className="space-y-3">
                  {parsedData.education.map((edu, index) => (
                    <div key={index}>
                      <p className="font-semibold">{edu.degree} in {edu.field}</p>
                      <p className="text-gray-600">{edu.institution}</p>
                      <p className="text-sm text-gray-500">{edu.year}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Certifications */}
            {parsedData.certifications && parsedData.certifications.length > 0 && (
              <div>
                <h3 className="text-lg font-semibold text-gray-800 mb-3">Certifications</h3>
                <ul className="list-disc list-inside space-y-1">
                  {parsedData.certifications.map((cert, index) => (
                    <li key={index} className="text-gray-700">{cert}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </DashboardLayout>
  );
};

export default AIResumeParser;
