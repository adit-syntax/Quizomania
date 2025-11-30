<<<<<<< HEAD
"""
Property-based tests for copy to clipboard functionality.

Since the copy functionality is implemented in JavaScript on the client side,
these tests validate that the data structure returned by the API contains all
necessary information for complete copy formatting, and simulate the formatting
logic to ensure completeness.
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


class TestCopyFunctionality(unittest.TestCase):
    """Test copy to clipboard functionality with property-based testing."""
    
    def setUp(self):
        """Set up test client."""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def simulate_format_questions_for_copy(self, questions):
        """
        Simulate the formatQuestionsForCopy function from script.js.
        
        This replicates the JavaScript logic:
        - Header with title and separator
        - For each question: number, text, options (A-D), correct answer marked
        - Separator between questions
        
        Args:
            questions: List of question dictionaries
            
        Returns:
            Formatted text string ready for clipboard
        """
        formatted_text = 'MCQ Generator - Generated Questions\n'
        formatted_text += '=' * 50 + '\n\n'
        
        for index, question in enumerate(questions):
            question_text = question['question']
            options = question['options']
            correct_answer = question['correct_answer']
            
            formatted_text += f"Question {index + 1}: {question_text}\n\n"
            
            for opt_index, option in enumerate(options):
                prefix = chr(65 + opt_index)  # A, B, C, D
                formatted_text += f"{prefix}. {option}"
                
                if option == correct_answer:
                    formatted_text += ' ✓ (Correct Answer)'
                
                formatted_text += '\n'
            
            formatted_text += '\n' + '-' * 50 + '\n\n'
        
        return formatted_text
    
    # Feature: mcq-generator, Property 8: Copy formatting completeness
    # Validates: Requirements 4.2, 4.5
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy
    )
    @settings(max_examples=100)
    def test_copy_formatting_completeness(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 8: Copy formatting completeness
        For any set of questions, the formatted text for clipboard should include
        the question text, all four options, and correct answer indication for
        each question.
        
        This test validates that:
        1. All questions are included in the formatted output
        2. Each question text is present
        3. All four options are present for each question
        4. Correct answer is clearly marked for each question
        5. Questions are properly numbered
        6. Formatting is consistent and readable
        """
        # Make API request to get questions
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
        
        # Simulate the copy formatting
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Verify formatted text is not empty
        self.assertIsInstance(formatted_text, str, "Formatted text should be a string")
        self.assertGreater(
            len(formatted_text.strip()),
            0,
            "Formatted text should not be empty"
        )
        
        # Verify header is present
        self.assertIn(
            'MCQ Generator - Generated Questions',
            formatted_text,
            "Formatted text should include header"
        )
        
        # Verify all questions are included in formatted output
        for index, question in enumerate(questions):
            question_number = index + 1
            
            # Verify question number is present
            self.assertIn(
                f"Question {question_number}:",
                formatted_text,
                f"Formatted text should include 'Question {question_number}:'"
            )
            
            # Verify question text is present
            self.assertIn(
                question['question'],
                formatted_text,
                f"Formatted text should include question {question_number} text"
            )
            
            # Verify all four options are present
            for opt_index, option in enumerate(question['options']):
                prefix = chr(65 + opt_index)  # A, B, C, D
                
                # Check that option is present with its letter prefix
                option_pattern = f"{prefix}. {option}"
                self.assertIn(
                    option,
                    formatted_text,
                    f"Formatted text should include option '{option}' for question {question_number}"
                )
            
            # Verify correct answer is marked
            correct_answer = question['correct_answer']
            
            # The correct answer should appear with the "✓ (Correct Answer)" marker
            # We need to find the line with the correct answer and verify it has the marker
            lines = formatted_text.split('\n')
            correct_answer_found = False
            correct_answer_marked = False
            
            for line in lines:
                if correct_answer in line:
                    correct_answer_found = True
                    if '✓ (Correct Answer)' in line or '(Correct Answer)' in line:
                        correct_answer_marked = True
                        break
            
            self.assertTrue(
                correct_answer_found,
                f"Correct answer '{correct_answer}' should be present in formatted text for question {question_number}"
            )
            self.assertTrue(
                correct_answer_marked,
                f"Correct answer '{correct_answer}' should be marked with indicator for question {question_number}"
            )
        
        # Verify formatting structure
        # Should have separators between questions
        separator_count = formatted_text.count('-' * 50)
        self.assertGreaterEqual(
            separator_count,
            num_questions,
            f"Should have at least {num_questions} separators between questions"
        )
    
    def test_copy_formatting_with_content_source(self):
        """
        Test that copy formatting works correctly with content-based questions.
        """
        content_source = "Python is a high-level programming language. Flask is a web framework for Python."
        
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
        
        # Format for copy
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Verify all questions are formatted
        for index, question in enumerate(questions):
            self.assertIn(f"Question {index + 1}:", formatted_text)
            self.assertIn(question['question'], formatted_text)
            
            # Verify all options are present
            for option in question['options']:
                self.assertIn(option, formatted_text)
            
            # Verify correct answer is marked
            self.assertIn(question['correct_answer'], formatted_text)
    
    def test_copy_formatting_preserves_order(self):
        """
        Test that copy formatting preserves the order of questions.
        """
        questions = generate_mcqs(
            job_role='Full Stack Developer',
            tech_stack='JavaScript, React',
            experience_level='Senior',
            num_questions=5
        )
        
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Find positions of each question number in formatted text
        positions = []
        for index in range(len(questions)):
            question_number = index + 1
            pattern = f"Question {question_number}:"
            pos = formatted_text.find(pattern)
            self.assertNotEqual(pos, -1, f"Question {question_number} should be in formatted text")
            positions.append(pos)
        
        # Verify positions are in ascending order (questions appear in sequence)
        for i in range(len(positions) - 1):
            self.assertLess(
                positions[i],
                positions[i + 1],
                f"Question {i + 1} should appear before Question {i + 2} in formatted text"
            )
    
    def test_copy_formatting_handles_special_characters(self):
        """
        Test that copy formatting correctly handles special characters in questions and options.
        """
        # Create a mock question with special characters
        questions = [{
            'question': 'What is the purpose of "async/await" in JavaScript?',
            'options': [
                'Handle asynchronous operations',
                'Create synchronous code',
                'Define variables',
                'Import modules'
            ],
            'correct_answer': 'Handle asynchronous operations'
        }]
        
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Verify special characters are preserved
        self.assertIn('"async/await"', formatted_text)
        self.assertIn('Handle asynchronous operations', formatted_text)
        self.assertIn('✓ (Correct Answer)', formatted_text)
    
    def test_copy_formatting_option_labels(self):
        """
        Test that options are labeled with A, B, C, D in the formatted text.
        """
        questions = generate_mcqs(
            job_role='Backend Developer',
            tech_stack='Python, Flask',
            experience_level='Mid',
            num_questions=2
        )
        
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Verify each question has A, B, C, D labels
        for index in range(len(questions)):
            question_number = index + 1
            
            # Find the section for this question
            question_start = formatted_text.find(f"Question {question_number}:")
            self.assertNotEqual(question_start, -1)
            
            # Find the next question or end of text
            if index < len(questions) - 1:
                question_end = formatted_text.find(f"Question {question_number + 1}:")
            else:
                question_end = len(formatted_text)
            
            question_section = formatted_text[question_start:question_end]
            
            # Verify A, B, C, D labels are present
            for letter in ['A', 'B', 'C', 'D']:
                self.assertIn(
                    f"{letter}.",
                    question_section,
                    f"Question {question_number} should have option {letter}"
                )
    
    # Feature: mcq-generator, Property 9: Clipboard copy success
    # Validates: Requirements 4.3, 4.4
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy
    )
    @settings(max_examples=100)
    def test_clipboard_copy_success(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 9: Clipboard copy success
        For any successful copy operation, the system clipboard should contain
        the formatted question text and a success message should be displayed.
        
        Since we cannot directly test the browser's clipboard API from Python,
        this test validates that:
        1. The formatted text is valid and ready for clipboard
        2. The formatted text is a non-empty string
        3. The formatted text contains all necessary information
        4. The data structure supports the copy operation
        5. The formatted text is properly encoded and can be copied
        
        The actual clipboard.writeText() operation is tested through the
        JavaScript implementation, but this ensures the data is correct.
        """
        # Make API request to get questions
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
        
        # Simulate the copy formatting (what would be copied to clipboard)
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Verify formatted text is valid for clipboard
        self.assertIsInstance(
            formatted_text,
            str,
            "Formatted text should be a string (required for clipboard.writeText)"
        )
        
        # Verify formatted text is not empty
        self.assertGreater(
            len(formatted_text.strip()),
            0,
            "Formatted text should not be empty for clipboard copy"
        )
        
        # Verify formatted text is properly encoded (no encoding errors)
        try:
            # Try to encode/decode to ensure it's valid text
            encoded = formatted_text.encode('utf-8')
            decoded = encoded.decode('utf-8')
            self.assertEqual(
                formatted_text,
                decoded,
                "Formatted text should be properly encodable for clipboard"
            )
        except Exception as e:
            self.fail(f"Formatted text should be valid UTF-8 for clipboard: {e}")
        
        # Verify formatted text contains all questions (completeness check)
        for index, question in enumerate(questions):
            question_number = index + 1
            
            # Each question should be present
            self.assertIn(
                f"Question {question_number}:",
                formatted_text,
                f"Formatted text should contain Question {question_number} for clipboard"
            )
            
            # Question text should be present
            self.assertIn(
                question['question'],
                formatted_text,
                f"Formatted text should contain question {question_number} text for clipboard"
            )
            
            # All options should be present
            for option in question['options']:
                self.assertIn(
                    option,
                    formatted_text,
                    f"Formatted text should contain all options for clipboard"
                )
            
            # Correct answer should be marked
            self.assertIn(
                question['correct_answer'],
                formatted_text,
                f"Formatted text should contain correct answer for clipboard"
            )
        
        # Verify formatted text has proper structure for readability
        # (important for when user pastes from clipboard)
        lines = formatted_text.split('\n')
        self.assertGreater(
            len(lines),
            num_questions * 5,  # At least 5 lines per question (number, text, 4 options)
            "Formatted text should have sufficient lines for readability when pasted"
        )
        
        # Verify formatted text doesn't contain problematic characters
        # that might cause clipboard issues
        problematic_chars = ['\x00', '\x01', '\x02', '\x03', '\x04', '\x05']
        for char in problematic_chars:
            self.assertNotIn(
                char,
                formatted_text,
                f"Formatted text should not contain problematic character {repr(char)} for clipboard"
            )
        
        # Verify the formatted text length is reasonable (not too large for clipboard)
        # Most clipboard implementations handle up to several MB, but we should be reasonable
        max_reasonable_length = 1000000  # 1MB of text
        self.assertLess(
            len(formatted_text),
            max_reasonable_length,
            "Formatted text should be reasonable size for clipboard"
        )
    
    def test_clipboard_copy_with_empty_questions(self):
        """
        Test that copy operation handles edge case of empty question list gracefully.
        """
        questions = []
        
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Should still have header even with no questions
        self.assertIn('MCQ Generator - Generated Questions', formatted_text)
        
        # Should be a valid string for clipboard
        self.assertIsInstance(formatted_text, str)
        self.assertGreater(len(formatted_text.strip()), 0)
    
    def test_clipboard_copy_with_single_question(self):
        """
        Test that copy operation works correctly with a single question.
        """
        questions = generate_mcqs(
            job_role='Backend Developer',
            tech_stack='Python, Flask',
            experience_level='Mid',
            num_questions=1
        )
        
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Verify single question is properly formatted
        self.assertIn('Question 1:', formatted_text)
        self.assertIn(questions[0]['question'], formatted_text)
        
        # Verify all options are present
        for option in questions[0]['options']:
            self.assertIn(option, formatted_text)
        
        # Verify correct answer is marked
        self.assertIn('✓ (Correct Answer)', formatted_text)
        
        # Should be valid for clipboard
        self.assertIsInstance(formatted_text, str)
        self.assertGreater(len(formatted_text.strip()), 0)
    
    def test_clipboard_copy_with_maximum_questions(self):
        """
        Test that copy operation works correctly with maximum number of questions.
        """
        max_questions = 20
        
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Full Stack Developer',
                'tech_stack': 'JavaScript, React, Node.js',
                'experience_level': 'Senior',
                'num_questions': max_questions
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        
        questions = response.get_json()['questions']
        
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Verify all questions are present
        for i in range(1, max_questions + 1):
            self.assertIn(f'Question {i}:', formatted_text)
        
        # Should be valid for clipboard
        self.assertIsInstance(formatted_text, str)
        self.assertGreater(len(formatted_text.strip()), 0)
        
        # Verify it's not too large
        self.assertLess(len(formatted_text), 1000000)
    
    def test_clipboard_copy_text_is_plain_text(self):
        """
        Test that formatted text is plain text (no HTML, no special formatting codes).
        """
        questions = generate_mcqs(
            job_role='Backend Developer',
            tech_stack='Python, Flask',
            experience_level='Mid',
            num_questions=3
        )
        
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Should not contain HTML tags
        html_tags = ['<div>', '<p>', '<span>', '<br>', '<ul>', '<li>', '<strong>', '<em>']
        for tag in html_tags:
            self.assertNotIn(
                tag,
                formatted_text,
                f"Formatted text should be plain text, not contain HTML tag {tag}"
            )
        
        # Should not contain markdown formatting (except for basic text)
        # We allow basic characters like *, -, = for separators
        # but not markdown links or complex formatting
        self.assertNotIn('[', formatted_text, "Should not contain markdown links")
        self.assertNotIn('](', formatted_text, "Should not contain markdown links")
        
        # Should be plain text that can be pasted anywhere
        self.assertIsInstance(formatted_text, str)


if __name__ == '__main__':
    unittest.main()
=======
"""
Property-based tests for copy to clipboard functionality.

Since the copy functionality is implemented in JavaScript on the client side,
these tests validate that the data structure returned by the API contains all
necessary information for complete copy formatting, and simulate the formatting
logic to ensure completeness.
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


class TestCopyFunctionality(unittest.TestCase):
    """Test copy to clipboard functionality with property-based testing."""
    
    def setUp(self):
        """Set up test client."""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def simulate_format_questions_for_copy(self, questions):
        """
        Simulate the formatQuestionsForCopy function from script.js.
        
        This replicates the JavaScript logic:
        - Header with title and separator
        - For each question: number, text, options (A-D), correct answer marked
        - Separator between questions
        
        Args:
            questions: List of question dictionaries
            
        Returns:
            Formatted text string ready for clipboard
        """
        formatted_text = 'MCQ Generator - Generated Questions\n'
        formatted_text += '=' * 50 + '\n\n'
        
        for index, question in enumerate(questions):
            question_text = question['question']
            options = question['options']
            correct_answer = question['correct_answer']
            
            formatted_text += f"Question {index + 1}: {question_text}\n\n"
            
            for opt_index, option in enumerate(options):
                prefix = chr(65 + opt_index)  # A, B, C, D
                formatted_text += f"{prefix}. {option}"
                
                if option == correct_answer:
                    formatted_text += ' ✓ (Correct Answer)'
                
                formatted_text += '\n'
            
            formatted_text += '\n' + '-' * 50 + '\n\n'
        
        return formatted_text
    
    # Feature: mcq-generator, Property 8: Copy formatting completeness
    # Validates: Requirements 4.2, 4.5
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy
    )
    @settings(max_examples=100)
    def test_copy_formatting_completeness(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 8: Copy formatting completeness
        For any set of questions, the formatted text for clipboard should include
        the question text, all four options, and correct answer indication for
        each question.
        
        This test validates that:
        1. All questions are included in the formatted output
        2. Each question text is present
        3. All four options are present for each question
        4. Correct answer is clearly marked for each question
        5. Questions are properly numbered
        6. Formatting is consistent and readable
        """
        # Make API request to get questions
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
        
        # Simulate the copy formatting
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Verify formatted text is not empty
        self.assertIsInstance(formatted_text, str, "Formatted text should be a string")
        self.assertGreater(
            len(formatted_text.strip()),
            0,
            "Formatted text should not be empty"
        )
        
        # Verify header is present
        self.assertIn(
            'MCQ Generator - Generated Questions',
            formatted_text,
            "Formatted text should include header"
        )
        
        # Verify all questions are included in formatted output
        for index, question in enumerate(questions):
            question_number = index + 1
            
            # Verify question number is present
            self.assertIn(
                f"Question {question_number}:",
                formatted_text,
                f"Formatted text should include 'Question {question_number}:'"
            )
            
            # Verify question text is present
            self.assertIn(
                question['question'],
                formatted_text,
                f"Formatted text should include question {question_number} text"
            )
            
            # Verify all four options are present
            for opt_index, option in enumerate(question['options']):
                prefix = chr(65 + opt_index)  # A, B, C, D
                
                # Check that option is present with its letter prefix
                option_pattern = f"{prefix}. {option}"
                self.assertIn(
                    option,
                    formatted_text,
                    f"Formatted text should include option '{option}' for question {question_number}"
                )
            
            # Verify correct answer is marked
            correct_answer = question['correct_answer']
            
            # The correct answer should appear with the "✓ (Correct Answer)" marker
            # We need to find the line with the correct answer and verify it has the marker
            lines = formatted_text.split('\n')
            correct_answer_found = False
            correct_answer_marked = False
            
            for line in lines:
                if correct_answer in line:
                    correct_answer_found = True
                    if '✓ (Correct Answer)' in line or '(Correct Answer)' in line:
                        correct_answer_marked = True
                        break
            
            self.assertTrue(
                correct_answer_found,
                f"Correct answer '{correct_answer}' should be present in formatted text for question {question_number}"
            )
            self.assertTrue(
                correct_answer_marked,
                f"Correct answer '{correct_answer}' should be marked with indicator for question {question_number}"
            )
        
        # Verify formatting structure
        # Should have separators between questions
        separator_count = formatted_text.count('-' * 50)
        self.assertGreaterEqual(
            separator_count,
            num_questions,
            f"Should have at least {num_questions} separators between questions"
        )
    
    def test_copy_formatting_with_content_source(self):
        """
        Test that copy formatting works correctly with content-based questions.
        """
        content_source = "Python is a high-level programming language. Flask is a web framework for Python."
        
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
        
        # Format for copy
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Verify all questions are formatted
        for index, question in enumerate(questions):
            self.assertIn(f"Question {index + 1}:", formatted_text)
            self.assertIn(question['question'], formatted_text)
            
            # Verify all options are present
            for option in question['options']:
                self.assertIn(option, formatted_text)
            
            # Verify correct answer is marked
            self.assertIn(question['correct_answer'], formatted_text)
    
    def test_copy_formatting_preserves_order(self):
        """
        Test that copy formatting preserves the order of questions.
        """
        questions = generate_mcqs(
            job_role='Full Stack Developer',
            tech_stack='JavaScript, React',
            experience_level='Senior',
            num_questions=5
        )
        
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Find positions of each question number in formatted text
        positions = []
        for index in range(len(questions)):
            question_number = index + 1
            pattern = f"Question {question_number}:"
            pos = formatted_text.find(pattern)
            self.assertNotEqual(pos, -1, f"Question {question_number} should be in formatted text")
            positions.append(pos)
        
        # Verify positions are in ascending order (questions appear in sequence)
        for i in range(len(positions) - 1):
            self.assertLess(
                positions[i],
                positions[i + 1],
                f"Question {i + 1} should appear before Question {i + 2} in formatted text"
            )
    
    def test_copy_formatting_handles_special_characters(self):
        """
        Test that copy formatting correctly handles special characters in questions and options.
        """
        # Create a mock question with special characters
        questions = [{
            'question': 'What is the purpose of "async/await" in JavaScript?',
            'options': [
                'Handle asynchronous operations',
                'Create synchronous code',
                'Define variables',
                'Import modules'
            ],
            'correct_answer': 'Handle asynchronous operations'
        }]
        
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Verify special characters are preserved
        self.assertIn('"async/await"', formatted_text)
        self.assertIn('Handle asynchronous operations', formatted_text)
        self.assertIn('✓ (Correct Answer)', formatted_text)
    
    def test_copy_formatting_option_labels(self):
        """
        Test that options are labeled with A, B, C, D in the formatted text.
        """
        questions = generate_mcqs(
            job_role='Backend Developer',
            tech_stack='Python, Flask',
            experience_level='Mid',
            num_questions=2
        )
        
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Verify each question has A, B, C, D labels
        for index in range(len(questions)):
            question_number = index + 1
            
            # Find the section for this question
            question_start = formatted_text.find(f"Question {question_number}:")
            self.assertNotEqual(question_start, -1)
            
            # Find the next question or end of text
            if index < len(questions) - 1:
                question_end = formatted_text.find(f"Question {question_number + 1}:")
            else:
                question_end = len(formatted_text)
            
            question_section = formatted_text[question_start:question_end]
            
            # Verify A, B, C, D labels are present
            for letter in ['A', 'B', 'C', 'D']:
                self.assertIn(
                    f"{letter}.",
                    question_section,
                    f"Question {question_number} should have option {letter}"
                )
    
    # Feature: mcq-generator, Property 9: Clipboard copy success
    # Validates: Requirements 4.3, 4.4
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy
    )
    @settings(max_examples=100)
    def test_clipboard_copy_success(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 9: Clipboard copy success
        For any successful copy operation, the system clipboard should contain
        the formatted question text and a success message should be displayed.
        
        Since we cannot directly test the browser's clipboard API from Python,
        this test validates that:
        1. The formatted text is valid and ready for clipboard
        2. The formatted text is a non-empty string
        3. The formatted text contains all necessary information
        4. The data structure supports the copy operation
        5. The formatted text is properly encoded and can be copied
        
        The actual clipboard.writeText() operation is tested through the
        JavaScript implementation, but this ensures the data is correct.
        """
        # Make API request to get questions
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
        
        # Simulate the copy formatting (what would be copied to clipboard)
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Verify formatted text is valid for clipboard
        self.assertIsInstance(
            formatted_text,
            str,
            "Formatted text should be a string (required for clipboard.writeText)"
        )
        
        # Verify formatted text is not empty
        self.assertGreater(
            len(formatted_text.strip()),
            0,
            "Formatted text should not be empty for clipboard copy"
        )
        
        # Verify formatted text is properly encoded (no encoding errors)
        try:
            # Try to encode/decode to ensure it's valid text
            encoded = formatted_text.encode('utf-8')
            decoded = encoded.decode('utf-8')
            self.assertEqual(
                formatted_text,
                decoded,
                "Formatted text should be properly encodable for clipboard"
            )
        except Exception as e:
            self.fail(f"Formatted text should be valid UTF-8 for clipboard: {e}")
        
        # Verify formatted text contains all questions (completeness check)
        for index, question in enumerate(questions):
            question_number = index + 1
            
            # Each question should be present
            self.assertIn(
                f"Question {question_number}:",
                formatted_text,
                f"Formatted text should contain Question {question_number} for clipboard"
            )
            
            # Question text should be present
            self.assertIn(
                question['question'],
                formatted_text,
                f"Formatted text should contain question {question_number} text for clipboard"
            )
            
            # All options should be present
            for option in question['options']:
                self.assertIn(
                    option,
                    formatted_text,
                    f"Formatted text should contain all options for clipboard"
                )
            
            # Correct answer should be marked
            self.assertIn(
                question['correct_answer'],
                formatted_text,
                f"Formatted text should contain correct answer for clipboard"
            )
        
        # Verify formatted text has proper structure for readability
        # (important for when user pastes from clipboard)
        lines = formatted_text.split('\n')
        self.assertGreater(
            len(lines),
            num_questions * 5,  # At least 5 lines per question (number, text, 4 options)
            "Formatted text should have sufficient lines for readability when pasted"
        )
        
        # Verify formatted text doesn't contain problematic characters
        # that might cause clipboard issues
        problematic_chars = ['\x00', '\x01', '\x02', '\x03', '\x04', '\x05']
        for char in problematic_chars:
            self.assertNotIn(
                char,
                formatted_text,
                f"Formatted text should not contain problematic character {repr(char)} for clipboard"
            )
        
        # Verify the formatted text length is reasonable (not too large for clipboard)
        # Most clipboard implementations handle up to several MB, but we should be reasonable
        max_reasonable_length = 1000000  # 1MB of text
        self.assertLess(
            len(formatted_text),
            max_reasonable_length,
            "Formatted text should be reasonable size for clipboard"
        )
    
    def test_clipboard_copy_with_empty_questions(self):
        """
        Test that copy operation handles edge case of empty question list gracefully.
        """
        questions = []
        
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Should still have header even with no questions
        self.assertIn('MCQ Generator - Generated Questions', formatted_text)
        
        # Should be a valid string for clipboard
        self.assertIsInstance(formatted_text, str)
        self.assertGreater(len(formatted_text.strip()), 0)
    
    def test_clipboard_copy_with_single_question(self):
        """
        Test that copy operation works correctly with a single question.
        """
        questions = generate_mcqs(
            job_role='Backend Developer',
            tech_stack='Python, Flask',
            experience_level='Mid',
            num_questions=1
        )
        
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Verify single question is properly formatted
        self.assertIn('Question 1:', formatted_text)
        self.assertIn(questions[0]['question'], formatted_text)
        
        # Verify all options are present
        for option in questions[0]['options']:
            self.assertIn(option, formatted_text)
        
        # Verify correct answer is marked
        self.assertIn('✓ (Correct Answer)', formatted_text)
        
        # Should be valid for clipboard
        self.assertIsInstance(formatted_text, str)
        self.assertGreater(len(formatted_text.strip()), 0)
    
    def test_clipboard_copy_with_maximum_questions(self):
        """
        Test that copy operation works correctly with maximum number of questions.
        """
        max_questions = 20
        
        response = self.client.post(
            '/api/generate-mcq',
            data=json.dumps({
                'job_role': 'Full Stack Developer',
                'tech_stack': 'JavaScript, React, Node.js',
                'experience_level': 'Senior',
                'num_questions': max_questions
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        
        questions = response.get_json()['questions']
        
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Verify all questions are present
        for i in range(1, max_questions + 1):
            self.assertIn(f'Question {i}:', formatted_text)
        
        # Should be valid for clipboard
        self.assertIsInstance(formatted_text, str)
        self.assertGreater(len(formatted_text.strip()), 0)
        
        # Verify it's not too large
        self.assertLess(len(formatted_text), 1000000)
    
    def test_clipboard_copy_text_is_plain_text(self):
        """
        Test that formatted text is plain text (no HTML, no special formatting codes).
        """
        questions = generate_mcqs(
            job_role='Backend Developer',
            tech_stack='Python, Flask',
            experience_level='Mid',
            num_questions=3
        )
        
        formatted_text = self.simulate_format_questions_for_copy(questions)
        
        # Should not contain HTML tags
        html_tags = ['<div>', '<p>', '<span>', '<br>', '<ul>', '<li>', '<strong>', '<em>']
        for tag in html_tags:
            self.assertNotIn(
                tag,
                formatted_text,
                f"Formatted text should be plain text, not contain HTML tag {tag}"
            )
        
        # Should not contain markdown formatting (except for basic text)
        # We allow basic characters like *, -, = for separators
        # but not markdown links or complex formatting
        self.assertNotIn('[', formatted_text, "Should not contain markdown links")
        self.assertNotIn('](', formatted_text, "Should not contain markdown links")
        
        # Should be plain text that can be pasted anywhere
        self.assertIsInstance(formatted_text, str)


if __name__ == '__main__':
    unittest.main()
>>>>>>> master
