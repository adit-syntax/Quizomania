# Design Document

## Overview

The MCQ Generator is a lightweight Flask web application that generates multiple-choice questions based on user-specified criteria. The application follows a simple client-server architecture with server-side rendering for the main page and a REST API endpoint for question generation. The system uses in-memory data generation to avoid external dependencies and ensure quick setup.

## Architecture

The application follows a traditional Flask MVC pattern:

- **Model Layer**: In-memory question generation logic (`generate_mcqs` function)
- **View Layer**: Jinja2 templates for HTML rendering (`templates/index.html`)
- **Controller Layer**: Flask route handlers in `app.py`
- **Client Layer**: Vanilla JavaScript for form handling and API interaction (`static/script.js`)

### Component Diagram

```
┌─────────────────────────────────────────┐
│           Browser (Client)              │
│  ┌─────────────────────────────────┐   │
│  │  index.html (Form + Results)    │   │
│  │  - style.css (Styling)          │   │
│  │  - script.js (API calls)        │   │
│  └─────────────────────────────────┘   │
└──────────────┬──────────────────────────┘
               │ HTTP GET / POST
               ▼
┌─────────────────────────────────────────┐
│         Flask Application               │
│  ┌─────────────────────────────────┐   │
│  │  Route Handlers (app.py)        │   │
│  │  - GET /                        │   │
│  │  - POST /api/generate-mcq       │   │
│  └──────────────┬──────────────────┘   │
│                 │                       │
│  ┌──────────────▼──────────────────┐   │
│  │  Business Logic                 │   │
│  │  - generate_mcqs()              │   │
│  └─────────────────────────────────┘   │
└─────────────────────────────────────────┘
```

## Components and Interfaces

### 1. Flask Application (`app.py`)

**Responsibilities:**
- Initialize Flask application
- Define route handlers
- Handle HTTP requests and responses
- Serve static files and templates

**Routes:**

```python
GET /
- Returns: Rendered HTML template (index.html)
- Purpose: Serve the main application page

POST /api/generate-mcq
- Request Body: {
    "job_role": string,
    "tech_stack": string,
    "experience_level": "Fresher" | "Mid" | "Senior",
    "num_questions": number,
    "content_source": string (optional),  // URL or extracted text
    "content_type": "url" | "text" | null (optional)
  }
- Response: {
    "questions": [
      {
        "question": string,
        "options": [string, string, string, string],
        "correct_answer": string
      }
    ]
  }
- Purpose: Generate MCQs based on criteria and optional content source

POST /api/upload-document
- Request: multipart/form-data with file upload
- Response: {
    "extracted_text": string,
    "filename": string
  }
- Purpose: Extract text from uploaded document/PDF
```

### 2. Question Generator (`generate_mcqs` function)

**Function Signature:**
```python
def generate_mcqs(job_role: str, tech_stack: str, experience_level: str, num_questions: int, content_source: str = None) -> list[dict]
```

**Responsibilities:**
- Generate dummy but plausible MCQs
- Vary question difficulty based on experience level
- Create questions relevant to job role and tech stack
- When content_source is provided, generate questions based on that content
- Return properly structured question objects

**Implementation Strategy:**
- Use predefined question templates
- Substitute job role and tech stack into templates
- If content_source provided, extract key concepts and generate questions from content
- Adjust complexity based on experience level
- Ensure each question has exactly 4 options with 1 correct answer

### 3. Content Extraction Functions

**Document/PDF Extraction:**
```python
def extract_text_from_pdf(file_path: str) -> str
def extract_text_from_docx(file_path: str) -> str
def extract_text_from_txt(file_path: str) -> str
```

**Responsibilities:**
- Extract readable text from uploaded files
- Handle different file formats (.pdf, .docx, .txt)
- Return cleaned text content

**Libraries:**
- PyPDF2 or pdfplumber for PDF extraction
- python-docx for DOCX extraction
- Built-in file operations for TXT

**Website Content Extraction:**
```python
def extract_text_from_url(url: str) -> str
```

**Responsibilities:**
- Fetch webpage content
- Parse HTML and extract readable text
- Remove scripts, styles, and navigation elements
- Return cleaned text content

**Libraries:**
- requests for HTTP requests
- BeautifulSoup4 for HTML parsing

### 4. Frontend Form Handler (`static/script.js`)

**Responsibilities:**
- Capture form submission
- Validate form inputs
- Make API calls to backend
- Render question results
- Handle copy-to-clipboard functionality

**Key Functions:**
```javascript
// Handle form submission
async function handleFormSubmit(event)

// Handle file upload
async function handleFileUpload(file)

// Handle URL input
async function handleUrlInput(url)

// Render questions in results area
function renderQuestions(questions)

// Copy all questions to clipboard
function copyAllQuestions()

// Display error messages
function showError(message)

// Display success messages
function showSuccess(message)
```

### 5. User Interface (`templates/index.html`, `static/style.css`)

**Responsibilities:**
- Display form for user input
- Show generated questions
- Provide copy functionality
- Maintain responsive layout

**Layout Structure:**
```
┌─────────────────────────────────┐
│         Page Header             │
├─────────────────────────────────┤
│  ┌───────────────────────────┐  │
│  │   Form Card               │  │
│  │  - Job Role Input         │  │
│  │  - Tech Stack Input       │  │
│  │  - Experience Dropdown    │  │
│  │  - Num Questions Input    │  │
│  │  - Content Source Section │  │
│  │    • File Upload          │  │
│  │    • OR Website URL       │  │
│  │  - Generate Button        │  │
│  └───────────────────────────┘  │
│                                 │
│  ┌───────────────────────────┐  │
│  │   Results Area            │  │
│  │  - Questions List         │  │
│  │  - Copy Button            │  │
│  └───────────────────────────┘  │
└─────────────────────────────────┘
```

## Data Models

### Question Object

```python
{
    "question": str,        # The question text
    "options": [str],       # List of exactly 4 option strings
    "correct_answer": str   # The correct answer (must match one option)
}
```

**Constraints:**
- `options` must contain exactly 4 strings
- `correct_answer` must be one of the values in `options`
- All fields are required and non-empty

### API Request Object

```python
{
    "job_role": str,              # e.g., "Backend Developer"
    "tech_stack": str,            # e.g., "Python, Flask, PostgreSQL"
    "experience_level": str,      # Must be "Fresher", "Mid", or "Senior"
    "num_questions": int,         # Must be positive integer
    "content_source": str,        # Optional: extracted text or URL
    "content_type": str           # Optional: "url" or "text"
}
```

### API Response Object

```python
{
    "questions": [Question]  # List of Question objects
}
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: API response structure completeness
*For any* valid POST request to /api/generate-mcq, the response should contain a "questions" list where each question object has "question" (string), "options" (list of exactly 4 strings), and "correct_answer" (string) fields.
**Validates: Requirements 2.1, 2.2, 2.4**

### Property 2: Correct answer validity
*For any* generated question, the correct_answer field must match exactly one of the four options in the options list.
**Validates: Requirements 2.3**

### Property 3: Question count matches request
*For any* valid API request with num_questions=N, the response should contain exactly N questions.
**Validates: Requirements 2.5**

### Property 4: Form submission with valid inputs
*For any* valid combination of job role, tech stack, experience level, and number of questions, submitting the form should trigger a POST request to /api/generate-mcq with the correct data structure.
**Validates: Requirements 1.2**

### Property 5: Form validation prevents invalid submission
*For any* form submission with one or more missing required fields, the system should display error messages and prevent the API call.
**Validates: Requirements 1.3**

### Property 6: Question rendering completeness
*For any* set of questions returned by the API, the rendered output should display all questions with their question text, all four options, and the correct answer clearly marked.
**Validates: Requirements 3.1, 3.2**

### Property 7: Question numbering
*For any* set of N questions displayed, each question should be numbered sequentially from 1 to N.
**Validates: Requirements 3.4**

### Property 8: Copy formatting completeness
*For any* set of questions, the formatted text for clipboard should include the question text, all four options, and correct answer indication for each question.
**Validates: Requirements 4.2, 4.5**

### Property 9: Clipboard copy success
*For any* successful copy operation, the system clipboard should contain the formatted question text and a success message should be displayed.
**Validates: Requirements 4.3, 4.4**

### Property 10: Question relevance to parameters
*For any* job role and tech stack provided, the generated questions should contain references to either the job role or tech stack in the question text or options.
**Validates: Requirements 7.1**

### Property 11: Experience level variation
*For any* two requests with identical job role and tech stack but different experience levels, the generated question sets should differ in content or complexity.
**Validates: Requirements 7.2**

### Property 12: Question structure consistency
*For any* valid input parameters, the generate_mcqs function should return a list of dictionaries, each with "question", "options", and "correct_answer" keys.
**Validates: Requirements 7.4**

### Property 13: Question uniqueness
*For any* generated question set, no two questions should have identical question text.
**Validates: Requirements 7.5**

### Property 14: Content-based question generation
*For any* request with a content_source provided, the generated questions should contain concepts, terms, or information present in the content source.
**Validates: Requirements 8.3**

### Property 15: Document text extraction
*For any* valid document file (.txt, .pdf, .docx), the extraction function should return non-empty text content.
**Validates: Requirements 8.1**

### Property 16: URL text extraction
*For any* valid website URL, the extraction function should fetch and return readable text content from the webpage.
**Validates: Requirements 8.2**

### Property 17: Fallback to default generation
*For any* request without a content_source, the question generation should proceed using only job role and tech stack parameters.
**Validates: Requirements 8.4**

## Error Handling

### Client-Side Errors

**Form Validation Errors:**
- Missing required fields: Display inline error message next to the field
- Invalid number of questions (e.g., negative, zero): Display error message
- Empty or whitespace-only inputs: Treat as missing fields

**API Call Errors:**
- Network failure: Display "Unable to connect to server" message
- Timeout: Display "Request timed out, please try again" message
- Non-200 response: Display "Error generating questions" with status code

**Clipboard Errors:**
- Clipboard API not available: Display "Copy not supported in this browser"
- Copy operation fails: Display "Failed to copy to clipboard"

### Server-Side Errors

**Request Validation:**
- Missing required fields in JSON: Return 400 Bad Request with error message
- Invalid experience_level value: Return 400 Bad Request with valid options
- Invalid num_questions (non-integer, negative): Return 400 Bad Request
- Malformed JSON: Return 400 Bad Request

**Internal Errors:**
- Question generation failure: Return 500 Internal Server Error
- Template rendering failure: Return 500 Internal Server Error

**Error Response Format:**
```python
{
    "error": str,  # Human-readable error message
    "code": str    # Error code for client handling (optional)
}
```

## Testing Strategy

### Unit Testing

The application will use Python's built-in `unittest` framework for unit tests. Unit tests will focus on:

**Backend Tests:**
- `test_generate_mcqs_returns_correct_count`: Verify function returns requested number of questions
- `test_generate_mcqs_structure`: Verify each question has required fields
- `test_generate_mcqs_with_content`: Verify questions generated from content source
- `test_extract_text_from_pdf`: Verify PDF text extraction
- `test_extract_text_from_url`: Verify URL text extraction
- `test_api_endpoint_valid_request`: Test /api/generate-mcq with valid input
- `test_api_endpoint_with_content`: Test /api/generate-mcq with content source
- `test_api_endpoint_invalid_request`: Test error handling for invalid inputs
- `test_api_endpoint_missing_fields`: Test 400 response for missing fields
- `test_upload_document_endpoint`: Test /api/upload-document with various file types

**Frontend Tests (using Jest or similar):**
- `test_form_submission_valid`: Test form submits with all fields filled
- `test_form_submission_with_file`: Test form submits with uploaded file
- `test_form_submission_with_url`: Test form submits with website URL
- `test_form_validation_empty_fields`: Test validation prevents submission
- `test_file_upload_handling`: Test file upload triggers extraction
- `test_render_questions`: Test questions render correctly in DOM
- `test_copy_button_appears`: Test copy button shows when questions present

### Property-Based Testing

The application will use **Hypothesis** (Python property-based testing library) for property-based tests. Each property test will run a minimum of 100 iterations.

**Property Test Implementation:**

Each property-based test will be tagged with a comment referencing the design document property:

```python
# Feature: mcq-generator, Property 1: API response structure completeness
@given(...)
def test_api_response_structure(...)
```

**Test Coverage:**

- Property 1-3: Test question generation function and API endpoint
- Property 4-5: Test form submission and validation (may require browser automation)
- Property 6-7: Test rendering logic
- Property 8-9: Test copy functionality
- Property 10-13: Test question generation logic
- Property 14-17: Test content extraction and content-based question generation

**Generator Strategies:**

For property-based tests, we'll create custom Hypothesis strategies:

```python
# Generate valid job roles
job_roles = st.sampled_from(['Backend Developer', 'Frontend Developer', 'Full Stack Developer', 'DevOps Engineer'])

# Generate valid tech stacks
tech_stacks = st.sampled_from(['Python/Flask', 'JavaScript/React', 'Java/Spring', 'Go/Gin'])

# Generate valid experience levels
experience_levels = st.sampled_from(['Fresher', 'Mid', 'Senior'])

# Generate valid question counts
num_questions = st.integers(min_value=1, max_value=20)
```

### Integration Testing

Integration tests will verify the complete flow:
- User submits form → API processes request → Questions displayed → Copy works

### Manual Testing Checklist

- [ ] Application starts with `python app.py`
- [ ] Form displays correctly on page load
- [ ] All form fields accept input
- [ ] Generate button triggers question generation
- [ ] Questions display in results area
- [ ] Copy button copies to clipboard
- [ ] Success message appears after copy
- [ ] Error messages display for invalid inputs
- [ ] Responsive layout works on mobile/tablet/desktop

## Implementation Notes

### Technology Choices

**Backend:**
- Flask 3.0+: Lightweight, simple routing, built-in development server
- Python 3.8+: Modern Python features, type hints support
- PyPDF2 or pdfplumber: PDF text extraction
- python-docx: DOCX file handling
- requests: HTTP requests for URL fetching
- BeautifulSoup4: HTML parsing for web content extraction

**Frontend:**
- Vanilla JavaScript: No build step, immediate execution
- CSS3: Modern styling with flexbox/grid for responsive layout
- No frameworks: Keeps bundle size minimal and setup simple

**Testing:**
- unittest: Built into Python, no additional dependencies for basic tests
- Hypothesis: Industry-standard property-based testing for Python

### Development Workflow

1. Set up project structure
2. Implement Flask application skeleton
3. Create content extraction functions (PDF, DOCX, URL)
4. Create question generation logic (with and without content source)
5. Build API endpoints (/api/generate-mcq, /api/upload-document)
6. Develop frontend HTML/CSS with file upload and URL input
7. Implement JavaScript form handling with file upload
8. Add question rendering
9. Implement copy functionality
10. Write unit tests
11. Write property-based tests
12. Manual testing and refinement

### Performance Considerations

- In-memory generation is fast (< 100ms for typical requests)
- No database queries or external API calls
- Static file serving is handled by Flask's built-in server
- For production, consider using Gunicorn or similar WSGI server

### Security Considerations

- Input validation on both client and server side
- File upload validation: Check file types, size limits (e.g., max 10MB)
- URL validation: Verify URL format, consider timeout for fetching
- Sanitize extracted content before processing
- No user data persistence (stateless application)
- No authentication required (single-user application)
- CORS not needed (same-origin requests)
- Sanitize user inputs before including in generated questions
- Consider rate limiting for URL fetching to prevent abuse

### Scalability Considerations

- Current design is single-user, single-instance
- For multi-user: Add session management or user accounts
- For high load: Add caching layer for common question sets
- For persistence: Add database for saving generated questions

### Browser Compatibility

- Target modern browsers (Chrome 90+, Firefox 88+, Safari 14+, Edge 90+)
- Clipboard API requires HTTPS in production (works on localhost)
- Fetch API is widely supported
- CSS Grid/Flexbox for layout
