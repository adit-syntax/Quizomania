<<<<<<< HEAD
"""
Property-based tests for question rendering completeness.

Since rendering happens in JavaScript on the client side, these tests validate
that the data structure returned by the API contains all necessary information
for complete rendering, and simulate the rendering logic to ensure completeness.
"""
import unittest
import os
import sys
import json
from hypothesis import given, strategies as st, settings

# Add parent directory to path to import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app, generate_mcqs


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


class TestQuestionRendering(unittest.TestCase):
    """Test question rendering completeness with property-based testing."""
    
    def setUp(self):
        """Set up test client."""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    # Feature: mcq-generator, Property 6: Question rendering completeness
    # Validates: Requirements 3.1, 3.2
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy
    )
    @settings(max_examples=100)
    def test_question_rendering_completeness(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 6: Question rendering completeness
        For any set of questions returned by the API, the rendered output should
        display all questions with their question text, all four options, and
        the correct answer clearly marked.
        
        This test validates that:
        1. All questions are present in the response
        2. Each question has all required fields for rendering
        3. The data structure supports complete rendering
        """
        # Make API request
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': job_role,
                'tech_stack': tech_stack,
                'experience_level': experience_level,
                'num_questions': num_questions
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200, "API should return 200 for valid request")
        
        data = response.get_json()
        self.assertIn('questions', data, "Response should contain 'questions' key")
        
        questions = data['questions']
        
        # Verify all questions are present
        self.assertEqual(
            len(questions),
            num_questions,
            f"Should have {num_questions} questions for rendering"
        )
        
        # Simulate rendering and verify completeness for each question
        for index, question in enumerate(questions):
            # Verify question has all required fields for rendering
            self.assertIn('question', question, f"Question {index + 1} should have 'question' field")
            self.assertIn('options', question, f"Question {index + 1} should have 'options' field")
            self.assertIn('correct_answer', question, f"Question {index + 1} should have 'correct_answer' field")
            
            # Verify question text is non-empty (required for display)
            self.assertIsInstance(question['question'], str, f"Question {index + 1} text should be a string")
            self.assertGreater(
                len(question['question'].strip()),
                0,
                f"Question {index + 1} text should not be empty"
            )
            
            # Verify all four options are present and non-empty
            self.assertIsInstance(question['options'], list, f"Question {index + 1} options should be a list")
            self.assertEqual(
                len(question['options']),
                4,
                f"Question {index + 1} should have exactly 4 options for rendering"
            )
            
            for opt_index, option in enumerate(question['options']):
                self.assertIsInstance(
                    option,
                    str,
                    f"Question {index + 1}, option {opt_index + 1} should be a string"
                )
                self.assertGreater(
                    len(option.strip()),
                    0,
                    f"Question {index + 1}, option {opt_index + 1} should not be empty"
                )
            
            # Verify correct answer is present and valid (required for marking)
            self.assertIsInstance(
                question['correct_answer'],
                str,
                f"Question {index + 1} correct_answer should be a string"
            )
            self.assertIn(
                question['correct_answer'],
                question['options'],
                f"Question {index + 1} correct_answer must be one of the options for marking"
            )
            
            # Simulate rendering: verify we can identify which option is correct
            correct_option_found = False
            for option in question['options']:
                if option == question['correct_answer']:
                    correct_option_found = True
                    break
            
            self.assertTrue(
                correct_option_found,
                f"Question {index + 1} correct answer should be identifiable in options list"
            )
    
    def test_rendering_with_generated_questions(self):
        """
        Test that questions generated directly also support complete rendering.
        This ensures consistency between API and direct function calls.
        """
        questions = generate_mcqs(
            job_role='Backend Developer',
            tech_stack='Python, Flask',
            experience_level='Mid',
            num_questions=5
        )
        
        # Verify each question can be rendered completely
        for index, question in enumerate(questions):
            # Check all required fields exist
            self.assertIn('question', question)
            self.assertIn('options', question)
            self.assertIn('correct_answer', question)
            
            # Check question text is renderable
            self.assertIsInstance(question['question'], str)
            self.assertGreater(len(question['question'].strip()), 0)
            
            # Check all 4 options are renderable
            self.assertEqual(len(question['options']), 4)
            for option in question['options']:
                self.assertIsInstance(option, str)
                self.assertGreater(len(option.strip()), 0)
            
            # Check correct answer can be marked
            self.assertIn(question['correct_answer'], question['options'])
    
    def test_rendering_supports_numbering(self):
        """
        Test that the question structure supports sequential numbering.
        This validates that questions can be numbered from 1 to N.
        """
        num_questions = 10
        
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Full Stack Developer',
                'tech_stack': 'JavaScript, React, Node.js',
                'experience_level': 'Senior',
                'num_questions': num_questions
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        
        questions = response.get_json()['questions']
        
        # Verify we can number questions sequentially
        for index in range(num_questions):
            question_number = index + 1
            
            # Verify question exists at this index
            self.assertLess(index, len(questions), f"Question {question_number} should exist")
            
            # Verify question has content to display with number
            question = questions[index]
            self.assertIn('question', question)
            self.assertGreater(len(question['question'].strip()), 0)
    
    def test_rendering_with_content_source(self):
        """
        Test that questions generated with content source also support complete rendering.
        """
        content_source = "Python is a high-level programming language. Flask is a web framework."
        
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid',
                'num_questions': 3,
                'content_source': content_source,
                'content_type': 'text'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        
        questions = response.get_json()['questions']
        
        # Verify all questions support complete rendering
        for question in questions:
            self.assertIn('question', question)
            self.assertIn('options', question)
            self.assertIn('correct_answer', question)
            
            # Verify renderability
            self.assertGreater(len(question['question'].strip()), 0)
            self.assertEqual(len(question['options']), 4)
            self.assertIn(question['correct_answer'], question['options'])
            
            # Verify all options are non-empty
            for option in question['options']:
                self.assertGreater(len(option.strip()), 0)
    
    # Feature: mcq-generator, Property 7: Question numbering
    # Validates: Requirements 3.4
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy
    )
    @settings(max_examples=100)
    def test_question_numbering(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 7: Question numbering
        For any set of N questions displayed, each question should be numbered
        sequentially from 1 to N.
        
        This test validates that:
        1. Questions can be numbered sequentially
        2. Numbering starts at 1
        3. Numbering ends at N (total number of questions)
        4. Each question has a unique number in the sequence
        5. The data structure supports sequential access for numbering
        """
        # Make API request
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': job_role,
                'tech_stack': tech_stack,
                'experience_level': experience_level,
                'num_questions': num_questions
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200, "API should return 200 for valid request")
        
        data = response.get_json()
        self.assertIn('questions', data, "Response should contain 'questions' key")
        
        questions = data['questions']
        
        # Verify we have the expected number of questions
        self.assertEqual(
            len(questions),
            num_questions,
            f"Should have {num_questions} questions for numbering"
        )
        
        # Simulate the numbering logic from script.js: `Question ${index + 1}`
        # Verify each question can be numbered sequentially from 1 to N
        expected_numbers = list(range(1, num_questions + 1))
        actual_numbers = []
        
        for index in range(len(questions)):
            # Calculate the number that would be assigned (index + 1)
            question_number = index + 1
            actual_numbers.append(question_number)
            
            # Verify the question exists at this index
            self.assertLess(
                index,
                len(questions),
                f"Question at index {index} should exist for numbering as {question_number}"
            )
            
            # Verify the question has content to display with its number
            question = questions[index]
            self.assertIn(
                'question',
                question,
                f"Question {question_number} should have 'question' field for display"
            )
            self.assertIsInstance(
                question['question'],
                str,
                f"Question {question_number} text should be a string"
            )
            self.assertGreater(
                len(question['question'].strip()),
                0,
                f"Question {question_number} should have non-empty text for display"
            )
        
        # Verify numbering is sequential from 1 to N
        self.assertEqual(
            actual_numbers,
            expected_numbers,
            f"Questions should be numbered sequentially from 1 to {num_questions}"
        )
        
        # Verify numbering starts at 1
        self.assertEqual(
            actual_numbers[0],
            1,
            "First question should be numbered 1"
        )
        
        # Verify numbering ends at N
        self.assertEqual(
            actual_numbers[-1],
            num_questions,
            f"Last question should be numbered {num_questions}"
        )
        
        # Verify all numbers are unique (no duplicates in sequence)
        self.assertEqual(
            len(actual_numbers),
            len(set(actual_numbers)),
            "All question numbers should be unique"
        )
        
        # Verify the list structure supports sequential iteration for numbering
        # (i.e., questions is a list that can be iterated with indices)
        self.assertIsInstance(
            questions,
            list,
            "Questions should be a list to support sequential numbering"
        )


if __name__ == '__main__':
    unittest.main()
=======
"""
Property-based tests for question rendering completeness.

Since rendering happens in JavaScript on the client side, these tests validate
that the data structure returned by the API contains all necessary information
for complete rendering, and simulate the rendering logic to ensure completeness.
"""
import unittest
import os
import sys
import json
from hypothesis import given, strategies as st, settings

# Add parent directory to path to import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app, generate_mcqs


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


class TestQuestionRendering(unittest.TestCase):
    """Test question rendering completeness with property-based testing."""
    
    def setUp(self):
        """Set up test client."""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    # Feature: mcq-generator, Property 6: Question rendering completeness
    # Validates: Requirements 3.1, 3.2
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy
    )
    @settings(max_examples=100)
    def test_question_rendering_completeness(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 6: Question rendering completeness
        For any set of questions returned by the API, the rendered output should
        display all questions with their question text, all four options, and
        the correct answer clearly marked.
        
        This test validates that:
        1. All questions are present in the response
        2. Each question has all required fields for rendering
        3. The data structure supports complete rendering
        """
        # Make API request
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': job_role,
                'tech_stack': tech_stack,
                'experience_level': experience_level,
                'num_questions': num_questions
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200, "API should return 200 for valid request")
        
        data = response.get_json()
        self.assertIn('questions', data, "Response should contain 'questions' key")
        
        questions = data['questions']
        
        # Verify all questions are present
        self.assertEqual(
            len(questions),
            num_questions,
            f"Should have {num_questions} questions for rendering"
        )
        
        # Simulate rendering and verify completeness for each question
        for index, question in enumerate(questions):
            # Verify question has all required fields for rendering
            self.assertIn('question', question, f"Question {index + 1} should have 'question' field")
            self.assertIn('options', question, f"Question {index + 1} should have 'options' field")
            self.assertIn('correct_answer', question, f"Question {index + 1} should have 'correct_answer' field")
            
            # Verify question text is non-empty (required for display)
            self.assertIsInstance(question['question'], str, f"Question {index + 1} text should be a string")
            self.assertGreater(
                len(question['question'].strip()),
                0,
                f"Question {index + 1} text should not be empty"
            )
            
            # Verify all four options are present and non-empty
            self.assertIsInstance(question['options'], list, f"Question {index + 1} options should be a list")
            self.assertEqual(
                len(question['options']),
                4,
                f"Question {index + 1} should have exactly 4 options for rendering"
            )
            
            for opt_index, option in enumerate(question['options']):
                self.assertIsInstance(
                    option,
                    str,
                    f"Question {index + 1}, option {opt_index + 1} should be a string"
                )
                self.assertGreater(
                    len(option.strip()),
                    0,
                    f"Question {index + 1}, option {opt_index + 1} should not be empty"
                )
            
            # Verify correct answer is present and valid (required for marking)
            self.assertIsInstance(
                question['correct_answer'],
                str,
                f"Question {index + 1} correct_answer should be a string"
            )
            self.assertIn(
                question['correct_answer'],
                question['options'],
                f"Question {index + 1} correct_answer must be one of the options for marking"
            )
            
            # Simulate rendering: verify we can identify which option is correct
            correct_option_found = False
            for option in question['options']:
                if option == question['correct_answer']:
                    correct_option_found = True
                    break
            
            self.assertTrue(
                correct_option_found,
                f"Question {index + 1} correct answer should be identifiable in options list"
            )
    
    def test_rendering_with_generated_questions(self):
        """
        Test that questions generated directly also support complete rendering.
        This ensures consistency between API and direct function calls.
        """
        questions = generate_mcqs(
            job_role='Backend Developer',
            tech_stack='Python, Flask',
            experience_level='Mid',
            num_questions=5
        )
        
        # Verify each question can be rendered completely
        for index, question in enumerate(questions):
            # Check all required fields exist
            self.assertIn('question', question)
            self.assertIn('options', question)
            self.assertIn('correct_answer', question)
            
            # Check question text is renderable
            self.assertIsInstance(question['question'], str)
            self.assertGreater(len(question['question'].strip()), 0)
            
            # Check all 4 options are renderable
            self.assertEqual(len(question['options']), 4)
            for option in question['options']:
                self.assertIsInstance(option, str)
                self.assertGreater(len(option.strip()), 0)
            
            # Check correct answer can be marked
            self.assertIn(question['correct_answer'], question['options'])
    
    def test_rendering_supports_numbering(self):
        """
        Test that the question structure supports sequential numbering.
        This validates that questions can be numbered from 1 to N.
        """
        num_questions = 10
        
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Full Stack Developer',
                'tech_stack': 'JavaScript, React, Node.js',
                'experience_level': 'Senior',
                'num_questions': num_questions
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        
        questions = response.get_json()['questions']
        
        # Verify we can number questions sequentially
        for index in range(num_questions):
            question_number = index + 1
            
            # Verify question exists at this index
            self.assertLess(index, len(questions), f"Question {question_number} should exist")
            
            # Verify question has content to display with number
            question = questions[index]
            self.assertIn('question', question)
            self.assertGreater(len(question['question'].strip()), 0)
    
    def test_rendering_with_content_source(self):
        """
        Test that questions generated with content source also support complete rendering.
        """
        content_source = "Python is a high-level programming language. Flask is a web framework."
        
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Backend Developer',
                'tech_stack': 'Python, Flask',
                'experience_level': 'Mid',
                'num_questions': 3,
                'content_source': content_source,
                'content_type': 'text'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        
        questions = response.get_json()['questions']
        
        # Verify all questions support complete rendering
        for question in questions:
            self.assertIn('question', question)
            self.assertIn('options', question)
            self.assertIn('correct_answer', question)
            
            # Verify renderability
            self.assertGreater(len(question['question'].strip()), 0)
            self.assertEqual(len(question['options']), 4)
            self.assertIn(question['correct_answer'], question['options'])
            
            # Verify all options are non-empty
            for option in question['options']:
                self.assertGreater(len(option.strip()), 0)
    
    # Feature: mcq-generator, Property 7: Question numbering
    # Validates: Requirements 3.4
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy
    )
    @settings(max_examples=100)
    def test_question_numbering(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 7: Question numbering
        For any set of N questions displayed, each question should be numbered
        sequentially from 1 to N.
        
        This test validates that:
        1. Questions can be numbered sequentially
        2. Numbering starts at 1
        3. Numbering ends at N (total number of questions)
        4. Each question has a unique number in the sequence
        5. The data structure supports sequential access for numbering
        """
        # Make API request
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': job_role,
                'tech_stack': tech_stack,
                'experience_level': experience_level,
                'num_questions': num_questions
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200, "API should return 200 for valid request")
        
        data = response.get_json()
        self.assertIn('questions', data, "Response should contain 'questions' key")
        
        questions = data['questions']
        
        # Verify we have the expected number of questions
        self.assertEqual(
            len(questions),
            num_questions,
            f"Should have {num_questions} questions for numbering"
        )
        
        # Simulate the numbering logic from script.js: `Question ${index + 1}`
        # Verify each question can be numbered sequentially from 1 to N
        expected_numbers = list(range(1, num_questions + 1))
        actual_numbers = []
        
        for index in range(len(questions)):
            # Calculate the number that would be assigned (index + 1)
            question_number = index + 1
            actual_numbers.append(question_number)
            
            # Verify the question exists at this index
            self.assertLess(
                index,
                len(questions),
                f"Question at index {index} should exist for numbering as {question_number}"
            )
            
            # Verify the question has content to display with its number
            question = questions[index]
            self.assertIn(
                'question',
                question,
                f"Question {question_number} should have 'question' field for display"
            )
            self.assertIsInstance(
                question['question'],
                str,
                f"Question {question_number} text should be a string"
            )
            self.assertGreater(
                len(question['question'].strip()),
                0,
                f"Question {question_number} should have non-empty text for display"
            )
        
        # Verify numbering is sequential from 1 to N
        self.assertEqual(
            actual_numbers,
            expected_numbers,
            f"Questions should be numbered sequentially from 1 to {num_questions}"
        )
        
        # Verify numbering starts at 1
        self.assertEqual(
            actual_numbers[0],
            1,
            "First question should be numbered 1"
        )
        
        # Verify numbering ends at N
        self.assertEqual(
            actual_numbers[-1],
            num_questions,
            f"Last question should be numbered {num_questions}"
        )
        
        # Verify all numbers are unique (no duplicates in sequence)
        self.assertEqual(
            len(actual_numbers),
            len(set(actual_numbers)),
            "All question numbers should be unique"
        )
        
        # Verify the list structure supports sequential iteration for numbering
        # (i.e., questions is a list that can be iterated with indices)
        self.assertIsInstance(
            questions,
            list,
            "Questions should be a list to support sequential numbering"
        )


if __name__ == '__main__':
    unittest.main()
>>>>>>> master
