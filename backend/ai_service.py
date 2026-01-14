import os
import json
import re
from typing import Dict, List, Any, Optional
from emergentintegrations.llm.chat import LlmChat, UserMessage
from dotenv import load_dotenv
import asyncio

load_dotenv()

class AIService:
    def __init__(self):
        self.api_key = os.getenv("EMERGENT_LLM_KEY")
        if not self.api_key:
            raise ValueError("EMERGENT_LLM_KEY not found in environment variables")
    
    def _create_chat(self, session_id: str, system_message: str) -> LlmChat:
        """Create a new LLM chat instance"""
        chat = LlmChat(
            api_key=self.api_key,
            session_id=session_id,
            system_message=system_message
        )
        # Use GPT-5.1 (recommended model)
        chat.with_model("openai", "gpt-5.1")
        return chat
    
    async def parse_resume(self, resume_text: str) -> Dict[str, Any]:
        """
        Parse resume text and extract structured information
        Returns: Dict with extracted fields (name, email, phone, skills, experience, education)
        """
        system_message = """You are an expert resume parser. Extract structured information from resumes.
        Return ONLY a valid JSON object with these fields:
        {
            "name": "Full Name",
            "email": "email@example.com",
            "phone": "+1234567890",
            "location": "City, State, Country",
            "linkedin_url": "URL or null",
            "current_title": "Current Job Title",
            "current_company": "Current Company",
            "total_experience": 5.5,
            "skills": ["skill1", "skill2"],
            "experience": [
                {
                    "company": "Company Name",
                    "title": "Job Title",
                    "start_date": "Jan 2020",
                    "end_date": "Present",
                    "description": "Brief description"
                }
            ],
            "education": [
                {
                    "institution": "University Name",
                    "degree": "Degree Type",
                    "field": "Field of Study",
                    "year": "2018"
                }
            ],
            "certifications": ["cert1", "cert2"],
            "work_authorization": "Authorized to work in US"
        }
        If any field is not found, use null or empty array. Ensure the response is valid JSON."""
        
        chat = self._create_chat("resume-parser", system_message)
        
        user_message = UserMessage(
            text=f"Parse this resume and extract information:\n\n{resume_text}"
        )
        
        response = await chat.send_message(user_message)
        
        # Extract JSON from response
        try:
            # Try to find JSON in the response
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                parsed_data = json.loads(json_match.group())
            else:
                parsed_data = json.loads(response)
            return parsed_data
        except json.JSONDecodeError:
            # If parsing fails, return a structured error
            return {
                "error": "Failed to parse resume",
                "raw_response": response
            }
    
    async def enhance_resume(self, resume_text: str, job_description: str) -> Dict[str, Any]:
        """
        Compare resume against job description and provide enhancement suggestions
        Returns: Dict with improvement suggestions, match score, and missing skills
        """
        system_message = """You are an expert career coach and resume consultant. 
        Analyze resumes against job descriptions and provide actionable improvement suggestions.
        Return ONLY a valid JSON object with this structure:
        {
            "match_score": 75,
            "overall_assessment": "Brief overall assessment",
            "strengths": ["strength1", "strength2"],
            "missing_skills": ["skill1", "skill2"],
            "suggestions": [
                {
                    "category": "Skills",
                    "suggestion": "Add these keywords...",
                    "priority": "high"
                }
            ],
            "experience_gaps": ["gap1", "gap2"],
            "keyword_recommendations": ["keyword1", "keyword2"],
            "formatting_tips": ["tip1", "tip2"]
        }
        Match score should be 0-100. Priority can be: high, medium, low."""
        
        chat = self._create_chat("resume-enhancer", system_message)
        
        user_message = UserMessage(
            text=f"""Job Description:
{job_description}

---

Candidate Resume:
{resume_text}

---

Analyze the resume against the job description and provide detailed improvement suggestions."""
        )
        
        response = await chat.send_message(user_message)
        
        try:
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                enhancement_data = json.loads(json_match.group())
            else:
                enhancement_data = json.loads(response)
            return enhancement_data
        except json.JSONDecodeError:
            return {
                "error": "Failed to enhance resume",
                "raw_response": response
            }
    
    async def match_candidates(
        self, 
        job_description: str, 
        required_skills: List[str],
        candidates: List[Dict[str, Any]],
        top_n: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Match candidates to a job using AI-powered semantic matching
        Returns: List of candidates with match scores and explanations
        """
        system_message = """You are an expert technical recruiter and talent matcher.
        Analyze candidates against job requirements and provide match scores with detailed explanations.
        Return ONLY a valid JSON array with this structure:
        [
            {
                "candidate_id": "uuid",
                "match_score": 85,
                "match_explanation": "Why this candidate matches",
                "matching_skills": ["skill1", "skill2"],
                "missing_skills": ["skill3"],
                "experience_relevance": "high",
                "strengths": ["strength1", "strength2"],
                "concerns": ["concern1"]
            }
        ]
        Match score should be 0-100. Experience relevance: high, medium, low.
        Order candidates by match_score descending."""
        
        chat = self._create_chat("candidate-matcher", system_message)
        
        # Format candidates for analysis
        candidates_text = "\n\n".join([
            f"""Candidate {i+1} (ID: {c.get('id', 'unknown')}):
- Name: {c.get('first_name', '')} {c.get('last_name', '')}
- Current Role: {c.get('current_title', 'N/A')} at {c.get('current_company', 'N/A')}
- Experience: {c.get('total_experience', 0)} years
- Skills: {', '.join(c.get('skills', []))}
- Education: {c.get('education', 'N/A')}
- Location: {c.get('location_city', 'N/A')}, {c.get('location_state', '')}
- Work Authorization: {c.get('work_authorization', 'N/A')}"""
            for i, c in enumerate(candidates)
        ])
        
        user_message = UserMessage(
            text=f"""Job Requirements:
{job_description}

Required Skills: {', '.join(required_skills)}

---

Candidates to Match:
{candidates_text}

---

Rank and match these candidates against the job requirements. Return top {top_n} matches."""
        )
        
        response = await chat.send_message(user_message)
        
        try:
            # Find JSON array in response
            json_match = re.search(r'\[[\s\S]*\]', response)
            if json_match:
                matches = json.loads(json_match.group())
            else:
                matches = json.loads(response)
            
            # Ensure we return at most top_n matches
            return matches[:top_n]
        except json.JSONDecodeError:
            return [{
                "error": "Failed to match candidates",
                "raw_response": response
            }]
    
    async def generate_job_description(
        self,
        title: str,
        department: str,
        key_responsibilities: List[str],
        required_skills: List[str],
        experience_level: str
    ) -> str:
        """
        Generate a professional job description using AI
        """
        system_message = """You are an expert HR professional and job description writer.
        Create compelling, professional job descriptions that attract top talent."""
        
        chat = self._create_chat("jd-generator", system_message)
        
        user_message = UserMessage(
            text=f"""Create a professional job description with these details:

Job Title: {title}
Department: {department}
Experience Level: {experience_level}

Key Responsibilities:
{chr(10).join(f'- {r}' for r in key_responsibilities)}

Required Skills:
{', '.join(required_skills)}

Format the job description with sections: Overview, Responsibilities, Requirements, Qualifications, Benefits."""
        )
        
        response = await chat.send_message(user_message)
        return response

# Global AI service instance
ai_service = AIService()
