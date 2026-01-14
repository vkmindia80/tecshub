import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

const getAuthHeaders = () => {
  const token = localStorage.getItem('access_token');
  return {
    Authorization: `Bearer ${token}`,
  };
};

// Parse resume from text or file
export const parseResume = async (resumeText = null, file = null) => {
  const formData = new FormData();
  
  if (file) {
    formData.append('file', file);
  } else if (resumeText) {
    formData.append('resume_text', resumeText);
  } else {
    throw new Error('Either resumeText or file must be provided');
  }
  
  const response = await axios.post(
    `${API_BASE_URL}/api/ai/parse-resume`,
    formData,
    {
      headers: {
        ...getAuthHeaders(),
        'Content-Type': 'multipart/form-data',
      },
    }
  );
  
  return response.data;
};

// Enhance resume against job description
export const enhanceResume = async (resumeText, jobDescription) => {
  const response = await axios.post(
    `${API_BASE_URL}/api/ai/enhance-resume`,
    {
      resume_text: resumeText,
      job_description: jobDescription,
    },
    {
      headers: getAuthHeaders(),
    }
  );
  
  return response.data;
};

// Match candidates to a requisition
export const matchCandidates = async (requisitionId, topN = 10) => {
  const response = await axios.post(
    `${API_BASE_URL}/api/ai/match-candidates`,
    {
      requisition_id: requisitionId,
      top_n: topN,
    },
    {
      headers: getAuthHeaders(),
    }
  );
  
  return response.data;
};

// Generate job description
export const generateJobDescription = async (jobData) => {
  const response = await axios.post(
    `${API_BASE_URL}/api/ai/generate-job-description`,
    jobData,
    {
      headers: getAuthHeaders(),
    }
  );
  
  return response.data;
};

// Check AI service health
export const checkAIHealth = async () => {
  const response = await axios.get(`${API_BASE_URL}/api/ai/health`);
  return response.data;
};
