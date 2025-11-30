# Requirements Document

## Introduction

The MCQ Generator is a web application that allows users to generate multiple-choice questions (MCQs) based on job role, technology stack, and experience level. The system provides a simple, single-page interface for generating and copying technical interview questions without requiring external API calls or complex setup.

## Glossary

- **MCQ Generator**: The web application system that generates multiple-choice questions
- **User**: A person interacting with the web interface to generate questions
- **Question Set**: A collection of generated MCQs based on user-specified criteria
- **Flask Application**: The Python web server that handles HTTP requests and serves content

## Requirements

### Requirement 1

**User Story:** As a user, I want to specify job criteria through a web form, so that I can generate relevant technical questions.

#### Acceptance Criteria

1. WHEN a user visits the root URL THEN the MCQ Generator SHALL display a form with fields for job role, tech stack, experience level, number of questions, and optional content source
2. WHEN a user submits the form with valid inputs THEN the MCQ Generator SHALL send a POST request to the API endpoint with the form data
3. WHEN a user submits the form with missing required fields THEN the MCQ Generator SHALL display inline error messages and prevent submission
4. WHERE the experience level field is present, the MCQ Generator SHALL provide exactly three options: Fresher, Mid, and Senior
5. WHEN the number of questions field is displayed THEN the MCQ Generator SHALL default to 5 questions
6. WHEN the form is displayed THEN the MCQ Generator SHALL provide options to attach a document, PDF, or specify a website URL as content source

### Requirement 2

**User Story:** As a user, I want to receive generated MCQs based on my criteria, so that I can review technical interview questions.

#### Acceptance Criteria

1. WHEN the API receives a valid POST request at /api/generate-mcq THEN the MCQ Generator SHALL return a JSON response containing a list of questions
2. WHEN generating questions THEN the MCQ Generator SHALL create questions with exactly 4 options each
3. WHEN generating questions THEN the MCQ Generator SHALL mark exactly one option as the correct answer for each question
4. WHEN questions are generated THEN the MCQ Generator SHALL ensure each question object contains question text, options list, and correct answer fields
5. WHEN the API processes a request THEN the MCQ Generator SHALL generate the exact number of questions specified in the request

### Requirement 3

**User Story:** As a user, I want to view generated questions on the web page, so that I can read and evaluate them easily.

#### Acceptance Criteria

1. WHEN the API returns questions successfully THEN the MCQ Generator SHALL display all questions in the results area
2. WHEN displaying questions THEN the MCQ Generator SHALL show the question text, all four options, and clearly mark the correct answer
3. WHEN rendering the results area THEN the MCQ Generator SHALL use a clean, readable format with proper spacing
4. WHEN questions are displayed THEN the MCQ Generator SHALL present them in a numbered or ordered format

### Requirement 4

**User Story:** As a user, I want to copy all generated questions to my clipboard, so that I can use them in other documents or applications.

#### Acceptance Criteria

1. WHEN questions are displayed THEN the MCQ Generator SHALL show a "Copy All Questions" button
2. WHEN a user clicks the copy button THEN the MCQ Generator SHALL format all questions, options, and correct answers as plain text
3. WHEN the copy operation completes successfully THEN the MCQ Generator SHALL copy the formatted text to the system clipboard
4. WHEN the text is copied to clipboard THEN the MCQ Generator SHALL display a success message to confirm the action
5. WHEN formatting questions for copying THEN the MCQ Generator SHALL include question text, all options, and correct answer indication for each question

### Requirement 5

**User Story:** As a developer, I want a simple project structure with minimal dependencies, so that I can set up and run the application quickly.

#### Acceptance Criteria

1. WHEN the project is structured THEN the MCQ Generator SHALL organize files into app.py, requirements.txt, templates/, and static/ directories
2. WHEN dependencies are specified THEN the MCQ Generator SHALL list only Flask in requirements.txt
3. WHEN the application starts THEN the MCQ Generator SHALL run with the commands: pip install -r requirements.txt followed by python app.py
4. WHEN the Flask application initializes THEN the MCQ Generator SHALL configure debug mode for development
5. WHEN serving static files THEN the MCQ Generator SHALL serve CSS from static/style.css and JavaScript from static/script.js

### Requirement 6

**User Story:** As a user, I want a clean and responsive interface, so that I can use the application comfortably on different devices.

#### Acceptance Criteria

1. WHEN the page loads THEN the MCQ Generator SHALL display a centered card layout with the form
2. WHEN styling the interface THEN the MCQ Generator SHALL use a neutral color palette with consistent typography
3. WHEN the page is viewed on different screen sizes THEN the MCQ Generator SHALL maintain readability and usability
4. WHEN displaying form elements THEN the MCQ Generator SHALL provide adequate spacing and visual hierarchy
5. WHEN showing error or success messages THEN the MCQ Generator SHALL use simple inline styling that fits the overall design

### Requirement 7

**User Story:** As a developer, I want the application to generate reasonable dummy MCQs, so that the system works without external API dependencies.

#### Acceptance Criteria

1. WHEN the generate_mcqs function is called THEN the MCQ Generator SHALL create questions based on the provided job role and tech stack parameters
2. WHEN generating questions THEN the MCQ Generator SHALL vary question content based on the experience level parameter
3. WHEN creating dummy questions THEN the MCQ Generator SHALL produce technically plausible questions and answers without calling external APIs
4. WHEN the function executes THEN the MCQ Generator SHALL return questions in the correct data structure format
5. WHEN generating multiple questions THEN the MCQ Generator SHALL create distinct questions rather than duplicates

### Requirement 8

**User Story:** As a user, I want to provide a document, PDF, or website URL as a content source, so that questions are generated based on specific material.

#### Acceptance Criteria

1. WHEN a user uploads a document or PDF THEN the MCQ Generator SHALL extract text content from the file
2. WHEN a user provides a website URL THEN the MCQ Generator SHALL fetch and extract text content from the webpage
3. WHEN content is provided from a document, PDF, or website THEN the MCQ Generator SHALL generate questions based on the extracted content
4. WHEN no content source is provided THEN the MCQ Generator SHALL generate questions based only on job role and tech stack
5. WHEN content extraction fails THEN the MCQ Generator SHALL display an error message and allow the user to retry or proceed without content source
6. WHEN a document or PDF is uploaded THEN the MCQ Generator SHALL accept common file formats including .txt, .pdf, and .docx
7. WHEN extracting content from a website THEN the MCQ Generator SHALL handle basic HTML parsing and extract readable text
