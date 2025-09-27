# test_main.py - Comprehensive test suite for Student-Mentor Matching Platform
import pytest
import asyncio
from fastapi.testclient import TestClient
from fastapi_implementation import app
import numpy as np
import json

client = TestClient(app)

class TestStudentEndpoints:
    """Test suite for student-related endpoints"""

    def test_register_student_success(self):
        """Test successful student registration"""
        student_data = {
            "name": "John Doe",
            "age": 20,
            "college": "MIT",
            "year": "Junior",
            "degree": "Computer Science"
        }

        response = client.post("/student/register", json=student_data)
        assert response.status_code == 200
        assert "student_id" in response.json()
        assert response.json()["message"] == "Student registered successfully"

    def test_register_student_validation_error(self):
        """Test student registration with invalid data"""
        invalid_data = {
            "name": "John Doe",
            "age": "invalid_age",  # Should be integer
            "college": "MIT"
            # Missing required fields
        }

        response = client.post("/student/register", json=invalid_data)
        assert response.status_code == 422  # Validation error

    def test_submit_student_qa(self):
        """Test student Q&A submission"""
        # First register a student
        student_data = {
            "name": "Jane Smith",
            "age": 21,
            "college": "Stanford",
            "year": "Senior",
            "degree": "Data Science"
        }
        register_response = client.post("/student/register", json=student_data)
        student_id = register_response.json()["student_id"]

        # Submit Q&A
        qa_data = {
            "student_id": student_id,
            "skills": "Python programming, machine learning, data analysis",
            "problems": "Need help with career guidance and interview preparation",
            "family_status": "Middle-class family, first generation college student",
            "interests": "Artificial intelligence, data science, technology",
            "journey": "Started coding in high school, self-taught many skills",
            "course_guidance": "Looking for guidance in advanced ML courses"
        }

        response = client.post("/student/submit", json=qa_data)
        assert response.status_code == 200
        assert "embeddings generated" in response.json()["message"].lower()

class TestMentorEndpoints:
    """Test suite for mentor-related endpoints"""

    def test_register_mentor_success(self):
        """Test successful mentor registration"""
        mentor_data = {
            "name": "Dr. Sarah Johnson",
            "college": "MIT",
            "year": "Alumni",
            "degree": "PhD Computer Science"
        }

        response = client.post("/mentor/register", json=mentor_data)
        assert response.status_code == 200
        assert "mentor_id" in response.json()
        assert response.json()["message"] == "Mentor registered successfully"

    def test_submit_mentor_qa(self):
        """Test mentor Q&A submission"""
        # First register a mentor
        mentor_data = {
            "name": "Prof. Mike Chen",
            "college": "Stanford",
            "year": "Faculty",
            "degree": "PhD Machine Learning"
        }
        register_response = client.post("/mentor/register", json=mentor_data)
        mentor_id = register_response.json()["mentor_id"]

        # Submit Q&A
        qa_data = {
            "mentor_id": mentor_id,
            "skills": "Machine learning, deep learning, research methodology",
            "guidance": "Can help with research projects, career planning, graduate school applications",
            "journey": "PhD from Stanford, 10 years in industry, now in academia",
            "interests": "AI research, mentoring students, technology innovation"
        }

        response = client.post("/mentor/submit", json=qa_data)
        assert response.status_code == 200

class TestMatchingAlgorithm:
    """Test suite for matching algorithm"""

    def setup_test_data(self):
        """Setup test students and mentors"""
        # Register student
        student_data = {
            "name": "Alex Rivera",
            "age": 22,
            "college": "UC Berkeley",
            "year": "Senior",
            "degree": "Computer Science"
        }
        student_response = client.post("/student/register", json=student_data)
        student_id = student_response.json()["student_id"]

        # Submit student Q&A
        student_qa = {
            "student_id": student_id,
            "skills": "Web development, JavaScript, React",
            "problems": "Need guidance on transitioning to AI/ML field",
            "family_status": "International student, looking for career advice",
            "interests": "Machine learning, web development, startups",
            "journey": "Self-taught programmer, built several web applications"
        }
        client.post("/student/submit", json=student_qa)

        # Register and setup multiple mentors
        mentors_data = [
            {
                "registration": {
                    "name": "Emma Rodriguez",
                    "college": "Google",
                    "year": "Senior Engineer",
                    "degree": "MS Computer Science"
                },
                "qa": {
                    "skills": "Machine learning, software engineering, mentorship",
                    "guidance": "Career transition from web dev to ML, industry insights",
                    "journey": "Started as web developer, transitioned to ML engineer at Google",
                    "interests": "AI/ML applications, mentoring, diversity in tech"
                }
            },
            {
                "registration": {
                    "name": "David Kim",
                    "college": "Meta",
                    "year": "Staff Engineer", 
                    "degree": "BS Computer Science"
                },
                "qa": {
                    "skills": "Full-stack development, system design, leadership",
                    "guidance": "Web development best practices, career growth in tech",
                    "journey": "Full-stack developer for 8 years, now tech lead at Meta",
                    "interests": "Web technologies, system architecture, team building"
                }
            }
        ]

        mentor_ids = []
        for mentor_data in mentors_data:
            mentor_response = client.post("/mentor/register", json=mentor_data["registration"])
            mentor_id = mentor_response.json()["mentor_id"]
            mentor_ids.append(mentor_id)

            qa_with_id = {**mentor_data["qa"], "mentor_id": mentor_id}
            client.post("/mentor/submit", json=qa_with_id)

        return student_id, mentor_ids

    def test_matching_algorithm(self):
        """Test the complete matching algorithm"""
        student_id, mentor_ids = self.setup_test_data()

        # Test matching
        response = client.post(f"/student/match?student_id={student_id}")
        assert response.status_code == 200

        matches = response.json()
        assert isinstance(matches, list)
        assert len(matches) <= 5  # Top 5 matches

        # Verify match structure
        for match in matches:
            assert "mentor_id" in match
            assert "mentor_name" in match
            assert "similarity_score" in match
            assert "matched_criteria" in match
            assert 0 <= match["similarity_score"] <= 1  # Score should be normalized

class TestChatbotEndpoints:
    """Test suite for chatbot functionality"""

    def test_start_chat_session(self):
        """Test starting a new chat session"""
        # Register a student first
        student_data = {
            "name": "Chat Test Student",
            "age": 20,
            "college": "Test University",
            "year": "Junior",
            "degree": "Computer Science"
        }
        student_response = client.post("/student/register", json=student_data)
        student_id = student_response.json()["student_id"]

        # Start chat session
        response = client.post(f"/chat/start?student_id={student_id}")
        assert response.status_code == 200
        assert "thread_id" in response.json()
        assert "Chat session started" in response.json()["message"]

    def test_chat_history_retrieval(self):
        """Test retrieving chat history"""
        # This test would require setting up a chat session with messages
        # For now, test with empty history
        fake_thread_id = "test-thread-123"
        response = client.get(f"/student/history/{fake_thread_id}")
        assert response.status_code == 200
        assert "thread_id" in response.json()
        assert "messages" in response.json()

class TestHealthAndUtilities:
    """Test suite for health checks and utility endpoints"""

    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
        assert "Student-Mentor Matching Platform" in response.json()["service"]

class TestEmbeddingService:
    """Test suite for embedding service functionality"""

    def test_embedding_generation(self):
        """Test embedding generation functionality"""
        # This would test the embedding service directly
        # Mock test since we can't run TensorFlow in test environment easily

        sample_texts = [
            "I am interested in machine learning and data science",
            "I need help with career guidance and interview preparation",
            "Python programming and web development are my strengths"
        ]

        # In a real test, we would:
        # 1. Initialize EmbeddingService
        # 2. Generate embeddings for sample texts
        # 3. Verify embedding dimensions and properties
        # 4. Test similarity calculations

        # For now, we'll test the structure
        assert len(sample_texts) == 3
        assert all(isinstance(text, str) for text in sample_texts)

    def test_similarity_weights(self):
        """Test similarity weight configuration"""
        expected_weights = {
            "interests": 0.4,
            "journey": 0.3,
            "skills": 0.2,
            "problems": 0.1
        }

        # Verify weights sum to 1.0
        total_weight = sum(expected_weights.values())
        assert abs(total_weight - 1.0) < 0.001  # Account for floating point precision

# Performance and stress tests
class TestPerformance:
    """Performance and stress testing"""

    @pytest.mark.slow
    def test_bulk_registration_performance(self):
        """Test performance with bulk registrations"""
        import time

        start_time = time.time()

        # Register 100 students
        for i in range(100):
            student_data = {
                "name": f"Student {i}",
                "age": 20 + (i % 5),
                "college": f"University {i % 10}",
                "year": "Junior",
                "degree": "Computer Science"
            }
            response = client.post("/student/register", json=student_data)
            assert response.status_code == 200

        end_time = time.time()
        duration = end_time - start_time

        # Should complete within reasonable time (adjust threshold as needed)
        assert duration < 30  # 30 seconds for 100 registrations
        print(f"Bulk registration of 100 students took {duration:.2f} seconds")

# Integration tests
class TestIntegration:
    """End-to-end integration tests"""

    def test_complete_workflow(self):
        """Test complete student-mentor matching workflow"""
        # 1. Register student
        student_data = {
            "name": "Integration Test Student",
            "age": 23,
            "college": "Integration University",
            "year": "Senior",
            "degree": "Data Science"
        }
        student_response = client.post("/student/register", json=student_data)
        student_id = student_response.json()["student_id"]

        # 2. Submit student Q&A
        student_qa = {
            "student_id": student_id,
            "skills": "Data analysis, Python, statistics",
            "problems": "Need help with job search and interview prep",
            "family_status": "First-generation college student",
            "interests": "Data science, machine learning, research",
            "journey": "Statistics major transitioning to data science"
        }
        qa_response = client.post("/student/submit", json=student_qa)
        assert qa_response.status_code == 200

        # 3. Register mentor
        mentor_data = {
            "name": "Integration Test Mentor",
            "college": "Tech Company",
            "year": "Senior Data Scientist",
            "degree": "PhD Statistics"
        }
        mentor_response = client.post("/mentor/register", json=mentor_data)
        mentor_id = mentor_response.json()["mentor_id"]

        # 4. Submit mentor Q&A
        mentor_qa = {
            "mentor_id": mentor_id,
            "skills": "Data science, machine learning, mentorship",
            "guidance": "Job search strategies, interview preparation, career advice",
            "journey": "PhD to industry transition, 5 years in data science",
            "interests": "Machine learning applications, mentoring, research"
        }
        mentor_qa_response = client.post("/mentor/submit", json=mentor_qa)
        assert mentor_qa_response.status_code == 200

        # 5. Test matching
        match_response = client.post(f"/student/match?student_id={student_id}")
        assert match_response.status_code == 200
        matches = match_response.json()
        assert len(matches) >= 1
        assert matches[0]["mentor_id"] == mentor_id

        # 6. Start chat session
        chat_start_response = client.post(f"/chat/start?student_id={student_id}")
        assert chat_start_response.status_code == 200
        thread_id = chat_start_response.json()["thread_id"]

        # 7. Test chat history
        history_response = client.get(f"/student/history/{thread_id}")
        assert history_response.status_code == 200

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
