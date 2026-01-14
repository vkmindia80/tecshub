#!/usr/bin/env python3
"""
Test script to verify AI integration is working
"""
import sys
sys.path.insert(0, '/app/backend')

import asyncio
from ai_service import ai_service

async def test_resume_parsing():
    """Test resume parsing functionality"""
    print("=" * 60)
    print("Testing AI Resume Parser")
    print("=" * 60)
    
    sample_resume = """
    John Doe
    Software Engineer
    john.doe@email.com | +1-555-0123 | San Francisco, CA
    LinkedIn: linkedin.com/in/johndoe
    
    SUMMARY
    Experienced Full Stack Developer with 5 years of experience in building scalable web applications.
    
    SKILLS
    Python, JavaScript, React, Node.js, MongoDB, PostgreSQL, AWS, Docker
    
    EXPERIENCE
    Senior Software Engineer | Tech Corp | Jan 2020 - Present
    - Led development of microservices architecture serving 1M+ users
    - Implemented CI/CD pipelines reducing deployment time by 60%
    
    Software Developer | StartupXYZ | Jun 2018 - Dec 2019
    - Developed full-stack web applications using React and Node.js
    - Collaborated with cross-functional teams
    
    EDUCATION
    Bachelor of Science in Computer Science | Stanford University | 2018
    
    CERTIFICATIONS
    AWS Certified Solutions Architect
    """
    
    try:
        print("\nParsing resume...")
        result = await ai_service.parse_resume(sample_resume)
        
        if 'error' in result:
            print(f"❌ Error: {result['error']}")
            return False
        
        print("✅ Resume parsed successfully!")
        print(f"\nExtracted Information:")
        print(f"  Name: {result.get('name', 'N/A')}")
        print(f"  Email: {result.get('email', 'N/A')}")
        print(f"  Phone: {result.get('phone', 'N/A')}")
        print(f"  Experience: {result.get('total_experience', 0)} years")
        print(f"  Skills: {', '.join(result.get('skills', [])[:5])}...")
        print(f"  Current Title: {result.get('current_title', 'N/A')}")
        return True
        
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        return False

async def test_resume_enhancement():
    """Test resume enhancement functionality"""
    print("\n" + "=" * 60)
    print("Testing AI Resume Enhancement")
    print("=" * 60)
    
    job_description = """
    We are looking for a Senior Python Developer with expertise in 
    FastAPI, MongoDB, and cloud services. Must have 5+ years of experience.
    """
    
    candidate_resume = """
    Software Engineer with 5 years experience in Python and JavaScript.
    Worked with Flask, Django, and MySQL databases.
    """
    
    try:
        print("\nAnalyzing resume against job description...")
        result = await ai_service.enhance_resume(candidate_resume, job_description)
        
        if 'error' in result:
            print(f"❌ Error: {result['error']}")
            return False
        
        print("✅ Analysis complete!")
        print(f"\nMatch Score: {result.get('match_score', 0)}/100")
        print(f"Assessment: {result.get('overall_assessment', 'N/A')}")
        print(f"Missing Skills: {', '.join(result.get('missing_skills', [])[:3])}")
        return True
        
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        return False

async def main():
    """Run all tests"""
    print("\n🤖 AI Integration Test Suite\n")
    
    # Test resume parsing
    test1 = await test_resume_parsing()
    
    # Test resume enhancement
    test2 = await test_resume_enhancement()
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    print(f"Resume Parsing: {'✅ PASS' if test1 else '❌ FAIL'}")
    print(f"Resume Enhancement: {'✅ PASS' if test2 else '❌ FAIL'}")
    print("\n" + "=" * 60)
    
    if test1 and test2:
        print("🎉 All AI integration tests passed!")
        return 0
    else:
        print("⚠️  Some tests failed. Check the output above.")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
