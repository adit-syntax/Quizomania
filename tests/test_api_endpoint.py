<<<<<<< HEAD
"""
Property-based and unit tests for API endpoints.
"""
import unittest
import os
import sys
import json
from hypothesis import given, strategies as st, settings

# Add parent directory to path to import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app


# Custom strategies for test data
job_roles = st.sampled_from([
    'Backend Developer', 'Frontend Developer', 'Full Stack Developer',
    'DevOps Engineer', 'Data Engineer', 'Mobile Developer'
])

tech_stacks = st.sampled_from([
    'Python, Flask, PostgreSQL',
    'JavaScript, React, Node.js',
    'Java, Spring Boot, MySQL',
    'Go, Gin, MongoDB',
    'Ruby, Rails, Redis',
    'C#, .NET, SQL Server'
])

experience_levels = st.sampled_from(['Fresher', 'Mid', 'Senior'])

num_questions_strategy = st.integers(min_value=1, max_value=20)


class TestAPIEndpoint(unittest.TestCase):
    """Test API endpoint with property-based testing."""
    
    def setUp(self):
        """Set up test client."""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    # Feature: mcq-generator, Property 1: API response structure completeness
    # Validates: Requirements 2.1, 2.2, 2.4
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy
    )
    @settings(max_examples=100)
    def test_api_response_structure_completeness(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 1: API response structure completeness
        For any valid POST request to /api/generate-mcq, the response should contain
        a "questions" list where each question object has "question" (string),
        "options" (list of exactly 4 strings), and "correct_answer" (string) fields.
        """
        # Prepare request data
        request_data = {
            "job_role": job_role,
            "tech_stack": tech_stack,
            "experience_level": experience_level,
            "num_questions": num_questions
        }
        
        # Make POST request
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps(request_data),
            content_type='application/json'
        )
        
        # Verify response status
        self.assertEqual(response.status_code, 200, f"Expected 200 status code, got {response.status_code}")
        
        # Parse response JSON
        response_data = json.loads(response.data)
        
        # Verify "questions" key exists
        self.assertIn("questions", response_data, "Response should contain 'questions' key")
        
        questions = response_data["questions"]
        
        # Verify it's a list
        self.assertIsInstance(questions, list, "Questions should be a list")
        
        # Verify each question has the correct structure
        for q in questions:
            self.assertIsInstance(q, dict, "Each question should be a dictionary")
            
            # Verify required keys exist
            self.assertIn("question", q, "Question should have 'question' key")
            self.assertIn("options", q, "Question should have 'options' key")
            self.assertIn("correct_answer", q, "Question should have 'correct_answer' key")
            
            # Verify types
            self.assertIsInstance(q["question"], str, "Question text should be a string")
            self.assertIsInstance(q["options"], list, "Options should be a list")
            self.assertIsInstance(q["correct_answer"], str, "Correct answer should be a string")
            
            # Verify options list has exactly 4 items
            self.assertEqual(len(q["options"]), 4, "Each question should have exactly 4 options")
            
            # Verify all options are strings
            for option in q["options"]:
                self.assertIsInstance(option, str, "Each option should be a string")
            
            # Verify correct answer is one of the options
            self.assertIn(q["correct_answer"], q["options"], 
                         f"Correct answer must be one of the options")


class TestAPIErrorHandling(unittest.TestCase):
    """Unit tests for API error handling."""
    
    def setUp(self):
        """Set up test client."""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def test_missing_required_fields_returns_400(self):
        """Test that missing required fields returns 400 status code."""
        # Test missing job_role
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "tech_stack": "Python, Flask",
                "experience_level": "Mid",
                "num_questions": 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        response_data = json.loads(response.data)
        self.assertIn("error", response_data)
        
        # Test missing tech_stack
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "experience_level": "Mid",
                "num_questions": 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        
        # Test missing experience_level
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "tech_stack": "Python, Flask",
                "num_questions": 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        
        # Test missing num_questions
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "tech_stack": "Python, Flask",
                "experience_level": "Mid"
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
    
    def test_invalid_experience_level_returns_400(self):
        """Test that invalid experience_level returns 400 status code."""
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "tech_stack": "Python, Flask",
                "experience_level": "Expert",  # Invalid
                "num_questions": 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        response_data = json.loads(response.data)
        self.assertIn("error", response_data)
        self.assertIn("experience_level", response_data["error"].lower())
    
    def test_invalid_num_questions_returns_400(self):
        """Test that invalid num_questions returns 400 status code."""
        # Test negative number
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "tech_stack": "Python, Flask",
                "experience_level": "Mid",
                "num_questions": -5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        response_data = json.loads(response.data)
        self.assertIn("error", response_data)
        
        # Test zero
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "tech_stack": "Python, Flask",
                "experience_level": "Mid",
                "num_questions": 0
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        
        # Test non-integer
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "tech_stack": "Python, Flask",
                "experience_level": "Mid",
                "num_questions": "five"
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
    
    def test_malformed_json_returns_400(self):
        """Test that malformed JSON returns 400 status code."""
        response = self.client.post(
            '/api/generate-mcq',
            data='{"job_role": "Backend Developer", invalid json',
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        response_data = json.loads(response.data)
        self.assertIn("error", response_data)
    
    def test_content_extraction_failure_handling(self):
        """Test that content extraction failures are handled properly."""
        # Test with invalid URL
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "tech_stack": "Python, Flask",
                "experience_level": "Mid",
                "num_questions": 5,
                "content_source": "http://this-url-does-not-exist-12345.com",
                "content_type": "url"
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 500)
        response_data = json.loads(response.data)
        self.assertIn("error", response_data)


if __name__ == '__main__':
    unittest.main()
=======
"""
Property-based and unit tests for API endpoints.
"""
import unittest
import os
import sys
import json
from hypothesis import given, strategies as st, settings

# Add parent directory to path to import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app


# Custom strategies for test data
job_roles = st.sampled_from([
    'Backend Developer', 'Frontend Developer', 'Full Stack Developer',
    'DevOps Engineer', 'Data Engineer', 'Mobile Developer'
])

tech_stacks = st.sampled_from([
    'Python, Flask, PostgreSQL',
    'JavaScript, React, Node.js',
    'Java, Spring Boot, MySQL',
    'Go, Gin, MongoDB',
    'Ruby, Rails, Redis',
    'C#, .NET, SQL Server'
])

experience_levels = st.sampled_from(['Fresher', 'Mid', 'Senior'])

num_questions_strategy = st.integers(min_value=1, max_value=20)


class TestAPIEndpoint(unittest.TestCase):
    """Test API endpoint with property-based testing."""
    
    def setUp(self):
        """Set up test client."""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    # Feature: mcq-generator, Property 1: API response structure completeness
    # Validates: Requirements 2.1, 2.2, 2.4
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy
    )
    @settings(max_examples=100)
    def test_api_response_structure_completeness(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 1: API response structure completeness
        For any valid POST request to /api/generate-mcq, the response should contain
        a "questions" list where each question object has "question" (string),
        "options" (list of exactly 4 strings), and "correct_answer" (string) fields.
        """
        # Prepare request data
        request_data = {
            "job_role": job_role,
            "tech_stack": tech_stack,
            "experience_level": experience_level,
            "num_questions": num_questions
        }
        
        # Make POST request
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps(request_data),
            content_type='application/json'
        )
        
        # Verify response status
        self.assertEqual(response.status_code, 200, f"Expected 200 status code, got {response.status_code}")
        
        # Parse response JSON
        response_data = json.loads(response.data)
        
        # Verify "questions" key exists
        self.assertIn("questions", response_data, "Response should contain 'questions' key")
        
        questions = response_data["questions"]
        
        # Verify it's a list
        self.assertIsInstance(questions, list, "Questions should be a list")
        
        # Verify each question has the correct structure
        for q in questions:
            self.assertIsInstance(q, dict, "Each question should be a dictionary")
            
            # Verify required keys exist
            self.assertIn("question", q, "Question should have 'question' key")
            self.assertIn("options", q, "Question should have 'options' key")
            self.assertIn("correct_answer", q, "Question should have 'correct_answer' key")
            
            # Verify types
            self.assertIsInstance(q["question"], str, "Question text should be a string")
            self.assertIsInstance(q["options"], list, "Options should be a list")
            self.assertIsInstance(q["correct_answer"], str, "Correct answer should be a string")
            
            # Verify options list has exactly 4 items
            self.assertEqual(len(q["options"]), 4, "Each question should have exactly 4 options")
            
            # Verify all options are strings
            for option in q["options"]:
                self.assertIsInstance(option, str, "Each option should be a string")
            
            # Verify correct answer is one of the options
            self.assertIn(q["correct_answer"], q["options"], 
                         f"Correct answer must be one of the options")


class TestAPIErrorHandling(unittest.TestCase):
    """Unit tests for API error handling."""
    
    def setUp(self):
        """Set up test client."""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def test_missing_required_fields_returns_400(self):
        """Test that missing required fields returns 400 status code."""
        # Test missing job_role
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "tech_stack": "Python, Flask",
                "experience_level": "Mid",
                "num_questions": 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        response_data = json.loads(response.data)
        self.assertIn("error", response_data)
        
        # Test missing tech_stack
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "experience_level": "Mid",
                "num_questions": 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        
        # Test missing experience_level
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "tech_stack": "Python, Flask",
                "num_questions": 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        
        # Test missing num_questions
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "tech_stack": "Python, Flask",
                "experience_level": "Mid"
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
    
    def test_invalid_experience_level_returns_400(self):
        """Test that invalid experience_level returns 400 status code."""
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "tech_stack": "Python, Flask",
                "experience_level": "Expert",  # Invalid
                "num_questions": 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        response_data = json.loads(response.data)
        self.assertIn("error", response_data)
        self.assertIn("experience_level", response_data["error"].lower())
    
    def test_invalid_num_questions_returns_400(self):
        """Test that invalid num_questions returns 400 status code."""
        # Test negative number
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "tech_stack": "Python, Flask",
                "experience_level": "Mid",
                "num_questions": -5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        response_data = json.loads(response.data)
        self.assertIn("error", response_data)
        
        # Test zero
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "tech_stack": "Python, Flask",
                "experience_level": "Mid",
                "num_questions": 0
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        
        # Test non-integer
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "tech_stack": "Python, Flask",
                "experience_level": "Mid",
                "num_questions": "five"
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
    
    def test_malformed_json_returns_400(self):
        """Test that malformed JSON returns 400 status code."""
        response = self.client.post(
            '/api/generate-mcq',
            data='{"job_role": "Backend Developer", invalid json',
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        response_data = json.loads(response.data)
        self.assertIn("error", response_data)
    
    def test_content_extraction_failure_handling(self):
        """Test that content extraction failures are handled properly."""
        # Test with invalid URL
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                "job_role": "Backend Developer",
                "tech_stack": "Python, Flask",
                "experience_level": "Mid",
                "num_questions": 5,
                "content_source": "http://this-url-does-not-exist-12345.com",
                "content_type": "url"
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 500)
        response_data = json.loads(response.data)
        self.assertIn("error", response_data)


if __name__ == '__main__':
    unittest.main()
>>>>>>> master
