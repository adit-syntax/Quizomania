# Implementation Plan

- [x] 1. Set up project structure and dependencies
  - Create app.py file in project root
  - Create requirements.txt with Flask, PyPDF2, python-docx, requests, beautifulsoup4, reportlab, and hypothesis dependencies
  - Create templates/ directory for HTML files
  - Create static/ directory for CSS and JavaScript files
  - Create tests/ directory for test files
  - _Requirements: 5.1, 5.2_

- [x] 2. Implement Flask application skeleton
  - Import Flask, render_template, request, jsonify, and werkzeug utilities
  - Initialize Flask app with __name__
  - Configure debug mode for development
  - Configure file upload settings (max file size, allowed extensions)
  - Add main block to run app with app.run(debug=True)
  - _Requirements: 5.3, 5.4_

- [x] 3. Implement content extraction functions
  - Create extract_text_from_pdf function using PyPDF2
  - Create extract_text_from_docx function using python-docx
  - Create extract_text_from_txt function using built-in file operations
  - Create extract_text_from_url function using requests and BeautifulSoup4
  - Add error handling for each extraction function
  - _Requirements: 8.1, 8.2, 8.6, 8.7_

- [x] 3.1 Write property test for document text extraction
  - **Property 15: Document text extraction**
  - **Validates: Requirements 8.1**

- [x] 3.2 Write property test for URL text extraction
  - **Property 16: URL text extraction**
  - **Validates: Requirements 8.2**

- [x] 4. Implement question generation logic
  - Create generate_mcqs function with parameters: job_role, tech_stack, experience_level, num_questions, content_source (optional)
  - Define question templates that incorporate job_role and tech_stack
  - Implement logic to vary question complexity based on experience_level
  - When content_source is provided, extract key concepts and generate questions from content
  - When content_source is None, generate questions based only on job_role and tech_stack
  - Ensure function returns list of dictionaries with question, options (4 items), and correct_answer
  - Ensure generated questions are distinct (no duplicates)
  - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 8.3, 8.4_

- [x] 4.1 Write property test for question generation structure
  - **Property 12: Question structure consistency**
  - **Validates: Requirements 7.4**

- [x] 4.2 Write property test for correct answer validity
  - **Property 2: Correct answer validity**
  - **Validates: Requirements 2.3**

- [x] 4.3 Write property test for question count
  - **Property 3: Question count matches request**
  - **Validates: Requirements 2.5**

- [x] 4.4 Write property test for question uniqueness
  - **Property 13: Question uniqueness**
  - **Validates: Requirements 7.5**

- [x] 4.5 Write property test for question relevance
  - **Property 10: Question relevance to parameters**
  - **Validates: Requirements 7.1**

- [x] 4.6 Write property test for experience level variation
  - **Property 11: Experience level variation**
  - **Validates: Requirements 7.2**

- [x] 4.7 Write property test for content-based question generation
  - **Property 14: Content-based question generation**
  - **Validates: Requirements 8.3**

- [x] 4.8 Write property test for fallback to default generation
  - **Property 17: Fallback to default generation**
  - **Validates: Requirements 8.4**

- [x] 5. Create document upload API endpoint
  - Implement POST route at /api/upload-document
  - Accept multipart/form-data file upload
  - Validate file type (.txt, .pdf, .docx)
  - Validate file size (max 10MB)
  - Call appropriate extraction function based on file type
  - Return JSON response with extracted_text and filename
  - Add error handling for invalid files and extraction failures
  - _Requirements: 8.1, 8.5, 8.6_

- [x] 5.1 Write unit tests for document upload endpoint
  - Test valid file upload returns extracted text
  - Test invalid file type returns 400
  - Test file size limit enforcement
  - Test extraction failure handling
  - _Requirements: 8.1, 8.5, 8.6_

- [x] 6. Create API endpoint for question generation
  - Implement POST route at /api/generate-mcq
  - Extract job_role, tech_stack, experience_level, num_questions, content_source, content_type from request JSON
  - Validate required fields (job_role, tech_stack, experience_level, num_questions) are present, return 400 if missing
  - Validate experience_level is one of: Fresher, Mid, Senior
  - Validate num_questions is positive integer
  - If content_type is "url", call extract_text_from_url with content_source
  - Call generate_mcqs function with extracted parameters and content
  - Return JSON response with questions list
  - Add error handling for malformed JSON, content extraction failures, and internal errors
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 8.2, 8.3, 8.5_

- [x] 6.1 Write property test for API response structure
  - **Property 1: API response structure completeness**
  - **Validates: Requirements 2.1, 2.2, 2.4**

- [x] 6.2 Write unit tests for API error handling
  - Test missing required fields returns 400
  - Test invalid experience_level returns 400
  - Test invalid num_questions returns 400
  - Test malformed JSON returns 400
  - Test content extraction failure handling
  - _Requirements: 2.1, 8.5_

- [x] 7. Checkpoint - Ensure backend tests pass
  - Run all backend tests and verify they pass
  - Ask the user if questions arise

- [x] 8. Create main page route
  - Implement GET route at /
  - Return render_template('index.html')
  - _Requirements: 1.1, 5.5_

- [x] 9. Build HTML template
  - Create templates/index.html
  - Add DOCTYPE, html, head, and body structure
  - Link to static/style.css in head
  - Create centered container/card for form
  - Add form with fields: job_role (text input), tech_stack (text input), experience_level (select with Fresher/Mid/Senior), num_questions (number input, default 5)
  - Add content source section with file upload input and URL text input
  - Add "Generate Questions" submit button
  - Create empty results area div for displaying questions
  - Link to static/script.js before closing body tag
  - _Requirements: 1.1, 1.4, 1.5, 1.6, 3.1_

- [x] 10. Implement CSS styling
  - Create static/style.css
  - Style body with neutral color palette and centered layout
  - Style form card with padding, border-radius, and shadow
  - Style form inputs with consistent spacing and typography
  - Style file upload and URL input sections
  - Style button with hover effects
  - Style results area with proper spacing
  - Add responsive design rules for mobile/tablet/desktop
  - Style error and success messages
  - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

- [x] 11. Implement form handling JavaScript
  - Create static/script.js
  - Add event listener for form submission
  - Prevent default form submission behavior
  - Extract form values: job_role, tech_stack, experience_level, num_questions
  - Handle file upload: if file selected, call /api/upload-document first
  - Handle URL input: if URL provided, include in request as content_source with content_type "url"
  - Validate all required fields are filled, show inline errors if missing
  - Make POST request to /api/generate-mcq with JSON body using fetch
  - Handle network errors and display error messages
  - Display content extraction errors from API
  - _Requirements: 1.2, 1.3, 1.6, 8.5_

- [x] 11.1 Write property test for form validation
  - **Property 5: Form validation prevents invalid submission**
  - **Validates: Requirements 1.3**

- [x] 12. Implement question rendering
  - In script.js, create renderQuestions function
  - Clear previous results from results area
  - Loop through questions array from API response
  - For each question, create numbered question element
  - Display question text
  - Display all 4 options
  - Clearly mark the correct answer (e.g., with color, icon, or label)
  - Append rendered questions to results area
  - _Requirements: 3.1, 3.2, 3.4_

- [x] 12.1 Write property test for question rendering completeness
  - **Property 6: Question rendering completeness**
  - **Validates: Requirements 3.1, 3.2**

- [x] 12.2 Write property test for question numbering
  - **Property 7: Question numbering**
  - **Validates: Requirements 3.4**

- [x] 13. Implement copy to clipboard functionality
  - Add "Copy All Questions" button to results area (hidden by default)
  - Show button when questions are rendered
  - Add click event listener to copy button
  - Create formatQuestionsForCopy function that concatenates all questions, options, and correct answers as plain text
  - Use navigator.clipboard.writeText to copy formatted text
  - Display success message after successful copy
  - Handle clipboard API errors and display error message
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_

- [x] 13.1 Write property test for copy formatting
  - **Property 8: Copy formatting completeness**
  - **Validates: Requirements 4.2, 4.5**

- [x] 13.2 Write property test for clipboard copy
  - **Property 9: Clipboard copy success**
  - **Validates: Requirements 4.3, 4.4**

- [x] 14. Final checkpoint - Ensure all tests pass
  - Run all tests (backend and frontend if applicable)
  - Verify the application runs successfully
  - Ask the user if questions arise
