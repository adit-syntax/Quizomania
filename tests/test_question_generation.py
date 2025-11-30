<<<<<<< HEAD
"""
Property-based tests for question generation functions.
"""
import unittest
import os
import sys
import re
from hypothesis import given, strategies as st, settings, assume

# Add parent directory to path to import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import generate_mcqs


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

content_source_strategy = st.one_of(
    st.none(),
    st.text(min_size=50, max_size=500).filter(lambda x: x.strip())
)


class TestQuestionGeneration(unittest.TestCase):
    """Test question generation with property-based testing."""
    
    # Feature: mcq-generator, Property 12: Question structure consistency
    # Validates: Requirements 7.4
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy,
        content_source=content_source_strategy
    )
    @settings(max_examples=100)
    def test_question_structure_consistency(self, job_role, tech_stack, experience_level, num_questions, content_source):
        """
        Property 12: Question structure consistency
        For any valid input parameters, the generate_mcqs function should return
        a list of dictionaries, each with "question", "options", and "correct_answer" keys.
        """
        questions = generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source)
        
        # Verify it's a list
        self.assertIsInstance(questions, list, "Result should be a list")
        
        # Verify each question has the correct structure
        for q in questions:
            self.assertIsInstance(q, dict, "Each question should be a dictionary")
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
    
    # Feature: mcq-generator, Property 2: Correct answer validity
    # Validates: Requirements 2.3
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy,
        content_source=content_source_strategy
    )
    @settings(max_examples=100)
    def test_correct_answer_validity(self, job_role, tech_stack, experience_level, num_questions, content_source):
        """
        Property 2: Correct answer validity
        For any generated question, the correct_answer field must match
        exactly one of the four options in the options list.
        """
        questions = generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source)
        
        for q in questions:
            self.assertIn(
                q["correct_answer"],
                q["options"],
                f"Correct answer '{q['correct_answer']}' must be one of the options: {q['options']}"
            )
    
    # Feature: mcq-generator, Property 3: Question count matches request
    # Validates: Requirements 2.5
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy,
        content_source=content_source_strategy
    )
    @settings(max_examples=100)
    def test_question_count_matches_request(self, job_role, tech_stack, experience_level, num_questions, content_source):
        """
        Property 3: Question count matches request
        For any valid API request with num_questions=N,
        the response should contain exactly N questions.
        """
        questions = generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source)
        
        self.assertEqual(
            len(questions),
            num_questions,
            f"Expected {num_questions} questions, but got {len(questions)}"
        )
    
    # Feature: mcq-generator, Property 13: Question uniqueness
    # Validates: Requirements 7.5
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy,
        content_source=content_source_strategy
    )
    @settings(max_examples=100)
    def test_question_uniqueness(self, job_role, tech_stack, experience_level, num_questions, content_source):
        """
        Property 13: Question uniqueness
        For any generated question set, no two questions should have identical question text.
        """
        questions = generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source)
        
        question_texts = [q["question"] for q in questions]
        unique_questions = set(question_texts)
        
        self.assertEqual(
            len(question_texts),
            len(unique_questions),
            f"Found duplicate questions. Total: {len(question_texts)}, Unique: {len(unique_questions)}"
        )
    
    # Feature: mcq-generator, Property 10: Question relevance to parameters
    # Validates: Requirements 7.1
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy
    )
    @settings(max_examples=100)
    def test_question_relevance_to_parameters(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 10: Question relevance to parameters
        For any job role and tech stack provided, the generated questions should
        contain references to either the job role or tech stack in the question text or options.
        """
        questions = generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source=None)
        
        # Parse tech stack into individual technologies
        tech_list = [tech.strip().lower() for tech in tech_stack.split(',')]
        job_role_lower = job_role.lower()
        
        for q in questions:
            # Combine question and options into searchable text
            searchable_text = (q["question"] + " " + " ".join(q["options"])).lower()
            
            # Check if job role or any tech from stack appears in the question
            has_job_role = job_role_lower in searchable_text
            has_tech = any(tech in searchable_text for tech in tech_list)
            
            self.assertTrue(
                has_job_role or has_tech,
                f"Question should reference job role '{job_role}' or tech stack '{tech_stack}'. "
                f"Question: {q['question']}"
            )
    
    # Feature: mcq-generator, Property 11: Experience level variation
    # Validates: Requirements 7.2
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        num_questions=st.integers(min_value=3, max_value=10)
    )
    @settings(max_examples=100)
    def test_experience_level_variation(self, job_role, tech_stack, num_questions):
        """
        Property 11: Experience level variation
        For any two requests with identical job role and tech stack but different
        experience levels, the generated question sets should differ in content or complexity.
        """
        # Generate questions for two different experience levels
        questions_fresher = generate_mcqs(job_role, tech_stack, "Fresher", num_questions, content_source=None)
        questions_senior = generate_mcqs(job_role, tech_stack, "Senior", num_questions, content_source=None)
        
        # Extract question texts
        fresher_texts = set(q["question"] for q in questions_fresher)
        senior_texts = set(q["question"] for q in questions_senior)
        
        # The question sets should have some differences
        # (not all questions should be identical)
        identical_count = len(fresher_texts & senior_texts)
        
        self.assertLess(
            identical_count,
            num_questions,
            f"Questions for different experience levels should vary. "
            f"Found {identical_count} identical questions out of {num_questions}"
        )
    
    # Feature: mcq-generator, Property 14: Content-based question generation
    # Validates: Requirements 8.3
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=st.integers(min_value=3, max_value=10)
    )
    @settings(max_examples=100)
    def test_content_based_question_generation(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 14: Content-based question generation
        For any request with a content_source provided that contains meaningful words,
        the generated questions should contain concepts, terms, or information present in the content source.
        """
        import re
        
        # Create content with known meaningful words
        sample_words = ['programming', 'database', 'algorithm', 'function', 'variable', 
                       'interface', 'implementation', 'testing', 'deployment', 'architecture',
                       'performance', 'security', 'scalability', 'optimization', 'framework']
        
        # Randomly select and combine words to create content
        import random
        selected_words = random.sample(sample_words, min(10, len(sample_words)))
        content_source = " ".join(selected_words * 3)  # Repeat to make it longer
        
        # Extract words from content (4+ characters)
        content_words = set(re.findall(r'\b[A-Za-z]{4,}\b', content_source.lower()))
        
        questions = generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source)
        
        # Check if at least some questions reference content
        questions_with_content_reference = 0
        
        for q in questions:
            searchable_text = (q["question"] + " " + " ".join(q["options"])).lower()
            question_words = set(re.findall(r'\b[A-Za-z]{4,}\b', searchable_text))
            
            # Check for overlap with content words
            if len(content_words & question_words) > 0:
                questions_with_content_reference += 1
        
        # At least some questions should reference the content
        self.assertGreater(
            questions_with_content_reference,
            0,
            "When content source is provided, at least some questions should reference it"
        )
    
    # Feature: mcq-generator, Property 17: Fallback to default generation
    # Validates: Requirements 8.4
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy
    )
    @settings(max_examples=100)
    def test_fallback_to_default_generation(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 17: Fallback to default generation
        For any request without a content_source, the question generation should
        proceed using only job role and tech stack parameters.
        """
        # Generate questions without content source
        questions = generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source=None)
        
        # Should still generate the requested number of questions
        self.assertEqual(len(questions), num_questions)
        
        # Questions should still be valid
        for q in questions:
            self.assertIn("question", q)
            self.assertIn("options", q)
            self.assertIn("correct_answer", q)
            self.assertEqual(len(q["options"]), 4)
            self.assertIn(q["correct_answer"], q["options"])


if __name__ == '__main__':
    unittest.main()
=======
"""
Property-based tests for question generation functions.
"""
import unittest
import os
import sys
import re
from hypothesis import given, strategies as st, settings, assume

# Add parent directory to path to import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import generate_mcqs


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

content_source_strategy = st.one_of(
    st.none(),
    st.text(min_size=50, max_size=500).filter(lambda x: x.strip())
)


class TestQuestionGeneration(unittest.TestCase):
    """Test question generation with property-based testing."""
    
    # Feature: mcq-generator, Property 12: Question structure consistency
    # Validates: Requirements 7.4
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy,
        content_source=content_source_strategy
    )
    @settings(max_examples=100)
    def test_question_structure_consistency(self, job_role, tech_stack, experience_level, num_questions, content_source):
        """
        Property 12: Question structure consistency
        For any valid input parameters, the generate_mcqs function should return
        a list of dictionaries, each with "question", "options", and "correct_answer" keys.
        """
        questions = generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source)
        
        # Verify it's a list
        self.assertIsInstance(questions, list, "Result should be a list")
        
        # Verify each question has the correct structure
        for q in questions:
            self.assertIsInstance(q, dict, "Each question should be a dictionary")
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
    
    # Feature: mcq-generator, Property 2: Correct answer validity
    # Validates: Requirements 2.3
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy,
        content_source=content_source_strategy
    )
    @settings(max_examples=100)
    def test_correct_answer_validity(self, job_role, tech_stack, experience_level, num_questions, content_source):
        """
        Property 2: Correct answer validity
        For any generated question, the correct_answer field must match
        exactly one of the four options in the options list.
        """
        questions = generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source)
        
        for q in questions:
            self.assertIn(
                q["correct_answer"],
                q["options"],
                f"Correct answer '{q['correct_answer']}' must be one of the options: {q['options']}"
            )
    
    # Feature: mcq-generator, Property 3: Question count matches request
    # Validates: Requirements 2.5
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy,
        content_source=content_source_strategy
    )
    @settings(max_examples=100)
    def test_question_count_matches_request(self, job_role, tech_stack, experience_level, num_questions, content_source):
        """
        Property 3: Question count matches request
        For any valid API request with num_questions=N,
        the response should contain exactly N questions.
        """
        questions = generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source)
        
        self.assertEqual(
            len(questions),
            num_questions,
            f"Expected {num_questions} questions, but got {len(questions)}"
        )
    
    # Feature: mcq-generator, Property 13: Question uniqueness
    # Validates: Requirements 7.5
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy,
        content_source=content_source_strategy
    )
    @settings(max_examples=100)
    def test_question_uniqueness(self, job_role, tech_stack, experience_level, num_questions, content_source):
        """
        Property 13: Question uniqueness
        For any generated question set, no two questions should have identical question text.
        """
        questions = generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source)
        
        question_texts = [q["question"] for q in questions]
        unique_questions = set(question_texts)
        
        self.assertEqual(
            len(question_texts),
            len(unique_questions),
            f"Found duplicate questions. Total: {len(question_texts)}, Unique: {len(unique_questions)}"
        )
    
    # Feature: mcq-generator, Property 10: Question relevance to parameters
    # Validates: Requirements 7.1
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy
    )
    @settings(max_examples=100)
    def test_question_relevance_to_parameters(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 10: Question relevance to parameters
        For any job role and tech stack provided, the generated questions should
        contain references to either the job role or tech stack in the question text or options.
        """
        questions = generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source=None)
        
        # Parse tech stack into individual technologies
        tech_list = [tech.strip().lower() for tech in tech_stack.split(',')]
        job_role_lower = job_role.lower()
        
        for q in questions:
            # Combine question and options into searchable text
            searchable_text = (q["question"] + " " + " ".join(q["options"])).lower()
            
            # Check if job role or any tech from stack appears in the question
            has_job_role = job_role_lower in searchable_text
            has_tech = any(tech in searchable_text for tech in tech_list)
            
            self.assertTrue(
                has_job_role or has_tech,
                f"Question should reference job role '{job_role}' or tech stack '{tech_stack}'. "
                f"Question: {q['question']}"
            )
    
    # Feature: mcq-generator, Property 11: Experience level variation
    # Validates: Requirements 7.2
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        num_questions=st.integers(min_value=3, max_value=10)
    )
    @settings(max_examples=100)
    def test_experience_level_variation(self, job_role, tech_stack, num_questions):
        """
        Property 11: Experience level variation
        For any two requests with identical job role and tech stack but different
        experience levels, the generated question sets should differ in content or complexity.
        """
        # Generate questions for two different experience levels
        questions_fresher = generate_mcqs(job_role, tech_stack, "Fresher", num_questions, content_source=None)
        questions_senior = generate_mcqs(job_role, tech_stack, "Senior", num_questions, content_source=None)
        
        # Extract question texts
        fresher_texts = set(q["question"] for q in questions_fresher)
        senior_texts = set(q["question"] for q in questions_senior)
        
        # The question sets should have some differences
        # (not all questions should be identical)
        identical_count = len(fresher_texts & senior_texts)
        
        self.assertLess(
            identical_count,
            num_questions,
            f"Questions for different experience levels should vary. "
            f"Found {identical_count} identical questions out of {num_questions}"
        )
    
    # Feature: mcq-generator, Property 14: Content-based question generation
    # Validates: Requirements 8.3
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=st.integers(min_value=3, max_value=10)
    )
    @settings(max_examples=100)
    def test_content_based_question_generation(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 14: Content-based question generation
        For any request with a content_source provided that contains meaningful words,
        the generated questions should contain concepts, terms, or information present in the content source.
        """
        import re
        
        # Create content with known meaningful words
        sample_words = ['programming', 'database', 'algorithm', 'function', 'variable', 
                       'interface', 'implementation', 'testing', 'deployment', 'architecture',
                       'performance', 'security', 'scalability', 'optimization', 'framework']
        
        # Randomly select and combine words to create content
        import random
        selected_words = random.sample(sample_words, min(10, len(sample_words)))
        content_source = " ".join(selected_words * 3)  # Repeat to make it longer
        
        # Extract words from content (4+ characters)
        content_words = set(re.findall(r'\b[A-Za-z]{4,}\b', content_source.lower()))
        
        questions = generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source)
        
        # Check if at least some questions reference content
        questions_with_content_reference = 0
        
        for q in questions:
            searchable_text = (q["question"] + " " + " ".join(q["options"])).lower()
            question_words = set(re.findall(r'\b[A-Za-z]{4,}\b', searchable_text))
            
            # Check for overlap with content words
            if len(content_words & question_words) > 0:
                questions_with_content_reference += 1
        
        # At least some questions should reference the content
        self.assertGreater(
            questions_with_content_reference,
            0,
            "When content source is provided, at least some questions should reference it"
        )
    
    # Feature: mcq-generator, Property 17: Fallback to default generation
    # Validates: Requirements 8.4
    @given(
        job_role=job_roles,
        tech_stack=tech_stacks,
        experience_level=experience_levels,
        num_questions=num_questions_strategy
    )
    @settings(max_examples=100)
    def test_fallback_to_default_generation(self, job_role, tech_stack, experience_level, num_questions):
        """
        Property 17: Fallback to default generation
        For any request without a content_source, the question generation should
        proceed using only job role and tech stack parameters.
        """
        # Generate questions without content source
        questions = generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source=None)
        
        # Should still generate the requested number of questions
        self.assertEqual(len(questions), num_questions)
        
        # Questions should still be valid
        for q in questions:
            self.assertIn("question", q)
            self.assertIn("options", q)
            self.assertIn("correct_answer", q)
            self.assertEqual(len(q["options"]), 4)
            self.assertIn(q["correct_answer"], q["options"])


if __name__ == '__main__':
    unittest.main()
>>>>>>> master
