<<<<<<< HEAD
"""
Property-based tests for form validation.

Since the form validation is implemented in JavaScript, this test validates
the backend API's handling of invalid/missing form data, which enforces
the same validation rules.
"""
import unittest
import os
import sys
from hypothesis import given, strategies as st, settings, assume
import json

# Add parent directory to path to import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app


# Custom strategies for test data
job_roles = st.one_of(
    st.just(''),  # Empty string
    st.text(min_size=0, max_size=0),  # Empty
    st.just('   '),  # Whitespace only
    st.text(min_size=1, max_size=100)  # Valid text
)

tech_stacks = st.one_of(
    st.just(''),  # Empty string
    st.text(min_size=0, max_size=0),  # Empty
    st.just('   '),  # Whitespace only
    st.text(min_size=1, max_size=100)  # Valid text
)

experience_levels = st.one_of(
    st.just(''),  # Empty string
    st.just('Invalid'),  # Invalid value
    st.just('Fresher'),  # Valid
    st.just('Mid'),  # Valid
    st.just('Senior')  # Valid
)

num_questions_values = st.one_of(
    st.just(''),  # Empty string
    st.just('abc'),  # Non-numeric
    st.integers(max_value=0),  # Zero or negative
    st.integers(min_value=1, max_value=50)  # Valid positive
)


class TestFormValidation(unittest.TestCase):
    """Test form validation with property-based testing."""
    
    def setUp(self):
        """Set up test client."""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    # Feature: mcq-generator, Property 5: Form validation prevents invalid submission
    # Validates: Requirements 1.3
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_values
    )
    @settings(max_examples=100)
    def test_form_validation_prevents_invalid_submission(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 5: Form validation prevents invalid submission
        For any form submission with one or more missing/invalid required fields,
        the system should reject the request with a 400 error.
        """
        # Determine if the input is valid
        is_valid = True
        
        # Check if required fields are empty or whitespace-only
        if not job_role or not job_role.strip():
            is_valid = False
        
        if not tech_stack or not tech_stack.strip():
            is_valid = False
        
        # Check if experience level is valid
        valid_experience_levels = ['Fresher', 'Mid', 'Senior']
        if not experience_level or experience_level not in valid_experience_levels:
            is_valid = False
        
        # Check if num_questions is a valid positive integer
        try:
            num_q = int(num_questions)
            if num_q <= 0:
                is_valid = False
        except (ValueError, TypeError):
            is_valid = False
        
        # Prepare request data
        request_data = {
            'job_role': job_role,
            'tech_stack': tech_stack,
            'experience_level': experience_level,
            'num_questions': num_questions
        }
        
        # Make request to API
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps(request_data),
            content_type='application/json'
        )
        
        if is_valid:
            # Valid input should return 200
            self.assertEqual(
                response.status_code,
                200,
                f"Valid input should return 200. Input: {request_data}, Response: {response.get_json()}"
            )
            
            # Response should contain questions
            data = response.get_json()
            self.assertIn('questions', data)
            self.assertIsInstance(data['questions'], list)
        else:
            # Invalid input should return 400
            self.assertEqual(
                response.status_code,
                400,
                f"Invalid input should return 400. Input: {request_data}, Response: {response.get_json()}"
            )
            
            # Response should contain error message
            data = response.get_json()
            self.assertIn('error', data)
            self.assertIsInstance(data['error'], str)
            self.assertGreater(len(data['error']), 0)
    
    def test_missing_fields_rejected(self):
        """Test that requests with missing required fields are rejected."""
        # Test missing job_role
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid',
                'num_questions': 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.get_json())
        
        # Test missing tech_stack
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'experience_level': 'Mid',
                'num_questions': 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.get_json())
        
        # Test missing experience_level
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'num_questions': 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.get_json())
        
        # Test missing num_questions
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.get_json())
    
    def test_empty_string_fields_rejected(self):
        """Test that empty string values are treated as missing fields."""
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': '',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid',
                'num_questions': 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.get_json())
    
    def test_invalid_experience_level_rejected(self):
        """Test that invalid experience levels are rejected."""
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Expert',  # Invalid
                'num_questions': 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn('error', data)
        self.assertIn('experience_level', data['error'].lower())
    
    def test_invalid_num_questions_rejected(self):
        """Test that invalid num_questions values are rejected."""
        # Test zero
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid',
                'num_questions': 0
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        
        # Test negative
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid',
                'num_questions': -5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        
        # Test non-numeric string
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid',
                'num_questions': 'five'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
    
    def test_valid_submission_accepted(self):
        """Test that valid submissions are accepted."""
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid',
                'num_questions': 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('questions', data)
        self.assertEqual(len(data['questions']), 5)


if __name__ == '__main__':
    unittest.main()

=======
"""
Property-based tests for form validation.

Since the form validation is implemented in JavaScript, this test validates
the backend API's handling of invalid/missing form data, which enforces
the same validation rules.
"""
import unittest
import os
import sys
from hypothesis import given, strategies as st, settings, assume
import json

# Add parent directory to path to import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app


# Custom strategies for test data
job_roles = st.one_of(
    st.just(''),  # Empty string
    st.text(min_size=0, max_size=0),  # Empty
    st.just('   '),  # Whitespace only
    st.text(min_size=1, max_size=100)  # Valid text
)

tech_stacks = st.one_of(
    st.just(''),  # Empty string
    st.text(min_size=0, max_size=0),  # Empty
    st.just('   '),  # Whitespace only
    st.text(min_size=1, max_size=100)  # Valid text
)

experience_levels = st.one_of(
    st.just(''),  # Empty string
    st.just('Invalid'),  # Invalid value
    st.just('Fresher'),  # Valid
    st.just('Mid'),  # Valid
    st.just('Senior')  # Valid
)

num_questions_values = st.one_of(
    st.just(''),  # Empty string
    st.just('abc'),  # Non-numeric
    st.integers(max_value=0),  # Zero or negative
    st.integers(min_value=1, max_value=50)  # Valid positive
)


class TestFormValidation(unittest.TestCase):
    """Test form validation with property-based testing."""
    
    def setUp(self):
        """Set up test client."""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    # Feature: mcq-generator, Property 5: Form validation prevents invalid submission
    # Validates: Requirements 1.3
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_values
    )
    @settings(max_examples=100)
    def test_form_validation_prevents_invalid_submission(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 5: Form validation prevents invalid submission
        For any form submission with one or more missing/invalid required fields,
        the system should reject the request with a 400 error.
        """
        # Determine if the input is valid
        is_valid = True
        
        # Check if required fields are empty or whitespace-only
        if not job_role or not job_role.strip():
            is_valid = False
        
        if not tech_stack or not tech_stack.strip():
            is_valid = False
        
        # Check if experience level is valid
        valid_experience_levels = ['Fresher', 'Mid', 'Senior']
        if not experience_level or experience_level not in valid_experience_levels:
            is_valid = False
        
        # Check if num_questions is a valid positive integer
        try:
            num_q = int(num_questions)
            if num_q <= 0:
                is_valid = False
        except (ValueError, TypeError):
            is_valid = False
        
        # Prepare request data
        request_data = {
            'job_role': job_role,
            'tech_stack': tech_stack,
            'experience_level': experience_level,
            'num_questions': num_questions
        }
        
        # Make request to API
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps(request_data),
            content_type='application/json'
        )
        
        if is_valid:
            # Valid input should return 200
            self.assertEqual(
                response.status_code,
                200,
                f"Valid input should return 200. Input: {request_data}, Response: {response.get_json()}"
            )
            
            # Response should contain questions
            data = response.get_json()
            self.assertIn('questions', data)
            self.assertIsInstance(data['questions'], list)
        else:
            # Invalid input should return 400
            self.assertEqual(
                response.status_code,
                400,
                f"Invalid input should return 400. Input: {request_data}, Response: {response.get_json()}"
            )
            
            # Response should contain error message
            data = response.get_json()
            self.assertIn('error', data)
            self.assertIsInstance(data['error'], str)
            self.assertGreater(len(data['error']), 0)
    
    def test_missing_fields_rejected(self):
        """Test that requests with missing required fields are rejected."""
        # Test missing job_role
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid',
                'num_questions': 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.get_json())
        
        # Test missing tech_stack
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'experience_level': 'Mid',
                'num_questions': 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.get_json())
        
        # Test missing experience_level
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'num_questions': 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.get_json())
        
        # Test missing num_questions
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.get_json())
    
    def test_empty_string_fields_rejected(self):
        """Test that empty string values are treated as missing fields."""
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': '',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid',
                'num_questions': 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.get_json())
    
    def test_invalid_experience_level_rejected(self):
        """Test that invalid experience levels are rejected."""
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Expert',  # Invalid
                'num_questions': 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn('error', data)
        self.assertIn('experience_level', data['error'].lower())
    
    def test_invalid_num_questions_rejected(self):
        """Test that invalid num_questions values are rejected."""
        # Test zero
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid',
                'num_questions': 0
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        
        # Test negative
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid',
                'num_questions': -5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        
        # Test non-numeric string
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid',
                'num_questions': 'five'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
    
    def test_valid_submission_accepted(self):
        """Test that valid submissions are accepted."""
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid',
                'num_questions': 5
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('questions', data)
        self.assertEqual(len(data['questions']), 5)


if __name__ == '__main__':
    unittest.main()

>>>>>>> master
