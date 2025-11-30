<<<<<<< HEAD
# MCQ Generator Flask Application
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import os
import PyPDF2
from docx import Document
import requests
from bs4 import BeautifulSoup

# Initialize Flask application
app = Flask(__name__)

# Configure debug mode for development
app.config['DEBUG'] = True

# Configure file upload settings
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['ALLOWED_EXTENSIONS'] = {'txt', 'pdf', 'docx'}

# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def extract_text_from_pdf(file_path):
    """
    Extract text content from a PDF file.
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Extracted text as a string
        
    Raises:
        Exception: If PDF extraction fails
    """
    try:
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        
        if not text.strip():
            raise Exception("No text could be extracted from the PDF")
        
        return text.strip()
    except Exception as e:
        raise Exception(f"Failed to extract text from PDF: {str(e)}")

def extract_text_from_docx(file_path):
    """
    Extract text content from a DOCX file.
    
    Args:
        file_path: Path to the DOCX file
        
    Returns:
        Extracted text as a string
        
    Raises:
        Exception: If DOCX extraction fails
    """
    try:
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text += paragraph.text + "\n"
        
        if not text.strip():
            raise Exception("No text could be extracted from the DOCX file")
        
        return text.strip()
    except Exception as e:
        raise Exception(f"Failed to extract text from DOCX: {str(e)}")

def extract_text_from_txt(file_path):
    """
    Extract text content from a TXT file.
    
    Args:
        file_path: Path to the TXT file
        
    Returns:
        Extracted text as a string
        
    Raises:
        Exception: If TXT extraction fails
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            text = file.read()
        
        if not text.strip():
            raise Exception("The text file is empty")
        
        return text.strip()
    except UnicodeDecodeError:
        # Try with different encoding if UTF-8 fails
        try:
            with open(file_path, 'r', encoding='latin-1') as file:
                text = file.read()
            
            if not text.strip():
                raise Exception("The text file is empty")
            
            return text.strip()
        except Exception as e:
            raise Exception(f"Failed to extract text from TXT: {str(e)}")
    except Exception as e:
        raise Exception(f"Failed to extract text from TXT: {str(e)}")

def extract_text_from_url(url):
    """
    Extract text content from a website URL.
    
    Args:
        url: Website URL to fetch content from
        
    Returns:
        Extracted text as a string
        
    Raises:
        Exception: If URL fetching or parsing fails
    """
    try:
        # Add timeout to prevent hanging
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        # Parse HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "header", "footer"]):
            script.decompose()
        
        # Get text content
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        if not text.strip():
            raise Exception("No text could be extracted from the URL")
        
        return text.strip()
    except requests.exceptions.Timeout:
        raise Exception("Request timed out while fetching URL")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to fetch URL: {str(e)}")
    except Exception as e:
        raise Exception(f"Failed to extract text from URL: {str(e)}")

def generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source=None):
    """
    Generate multiple-choice questions based on job criteria and optional content source.
    
    Args:
        job_role: The job role (e.g., "Backend Developer")
        tech_stack: The technology stack (e.g., "Python, Flask, PostgreSQL")
        experience_level: Experience level - "Fresher", "Mid", or "Senior"
        num_questions: Number of questions to generate
        content_source: Optional text content to base questions on
        
    Returns:
        List of question dictionaries with 'question', 'options', and 'correct_answer' keys
    """
    import re
    import random
    
    questions = []
    used_questions = set()
    
    # Parse tech stack into individual technologies
    tech_list = [tech.strip() for tech in tech_stack.split(',')]
    
    # Extract key concepts from content source if provided
    content_concepts = []
    if content_source:
        # Extract meaningful words (longer than 3 characters, alphanumeric)
        words = re.findall(r'\b[A-Za-z]{4,}\b', content_source)
        # Get unique words and take most common ones
        word_freq = {}
        for word in words:
            word_lower = word.lower()
            if word_lower not in ['that', 'this', 'with', 'from', 'have', 'been', 'were', 'will', 'would', 'could', 'should']:
                word_freq[word_lower] = word_freq.get(word_lower, 0) + 1
        
        # Sort by frequency and take top concepts
        sorted_concepts = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        content_concepts = [concept for concept, _ in sorted_concepts[:20]]
        
        # If no meaningful concepts found, don't use content-based generation
        if not content_concepts:
            content_source = None
    
    # Question templates based on experience level
    if experience_level == "Fresher":
        templates = [
            {
                "question": "What is {tech} primarily used for in {role}?",
                "options": [
                    "{tech} is used for building web applications",
                    "{tech} is used for database management",
                    "{tech} is used for version control",
                    "{tech} is used for testing"
                ],
                "correct_idx": 0
            },
            {
                "question": "Which of the following is a key responsibility of a {role}?",
                "options": [
                    "Writing and maintaining code",
                    "Managing company finances",
                    "Designing marketing campaigns",
                    "Conducting sales meetings"
                ],
                "correct_idx": 0
            },
            {
                "question": "In {tech}, what does the basic syntax look like?",
                "options": [
                    "Simple and readable with clear structure",
                    "Complex with many special characters",
                    "Only uses binary code",
                    "Requires assembly language"
                ],
                "correct_idx": 0
            }
        ]
    elif experience_level == "Mid":
        templates = [
            {
                "question": "How would you optimize {tech} performance in a {role} project?",
                "options": [
                    "Use caching, indexing, and efficient algorithms",
                    "Add more servers without optimization",
                    "Ignore performance until production",
                    "Only focus on frontend optimization"
                ],
                "correct_idx": 0
            },
            {
                "question": "What design pattern is most suitable for {tech} in {role} work?",
                "options": [
                    "MVC or similar architectural patterns",
                    "No pattern needed",
                    "Only use procedural code",
                    "Random code organization"
                ],
                "correct_idx": 0
            },
            {
                "question": "How do you handle errors in {tech} applications?",
                "options": [
                    "Implement try-catch blocks and logging",
                    "Ignore all errors",
                    "Let the application crash",
                    "Only handle errors in production"
                ],
                "correct_idx": 0
            }
        ]
    else:  # Senior
        templates = [
            {
                "question": "How would you architect a scalable system using {tech} for a {role} team?",
                "options": [
                    "Use microservices, load balancing, and distributed systems",
                    "Build everything in a single monolithic application",
                    "Avoid any architectural planning",
                    "Copy existing systems without modification"
                ],
                "correct_idx": 0
            },
            {
                "question": "What are the trade-offs of using {tech} in an enterprise {role} environment?",
                "options": [
                    "Balance between performance, maintainability, and team expertise",
                    "No trade-offs exist",
                    "Always choose the newest technology",
                    "Ignore business requirements"
                ],
                "correct_idx": 0
            },
            {
                "question": "How would you mentor junior developers on {tech} best practices as a {role}?",
                "options": [
                    "Code reviews, pair programming, and documentation",
                    "Let them figure it out alone",
                    "Only criticize their work",
                    "Avoid any mentoring activities"
                ],
                "correct_idx": 0
            }
        ]
    
    # Content-based templates if content source is provided
    content_templates = []
    if content_concepts:
        content_templates = [
            {
                "question": "Based on the content, what is the significance of {concept}?",
                "options": [
                    "{concept} is a key concept discussed in the material",
                    "{concept} is not mentioned in the content",
                    "{concept} is only briefly referenced",
                    "{concept} is contradicted by the content"
                ],
                "correct_idx": 0
            },
            {
                "question": "How does {concept} relate to {tech} in the context of {role}?",
                "options": [
                    "{concept} is directly applicable to {tech} development",
                    "{concept} has no relation to {tech}",
                    "{concept} contradicts {tech} principles",
                    "{concept} is obsolete for {tech}"
                ],
                "correct_idx": 0
            }
        ]
    
    # Generate questions
    attempt_count = 0
    max_attempts = num_questions * 50  # Increased to handle more variations
    
    while len(questions) < num_questions and attempt_count < max_attempts:
        attempt_count += 1
        
        # Choose template source
        if content_concepts and random.random() < 0.6:  # 60% content-based if available
            template = random.choice(content_templates)
            tech = random.choice(tech_list)
            concept = random.choice(content_concepts)
            
            question_text = template["question"].format(
                concept=concept.capitalize(),
                tech=tech,
                role=job_role
            )
            options = [
                opt.format(concept=concept.capitalize(), tech=tech, role=job_role)
                for opt in template["options"]
            ]
        else:
            template = random.choice(templates)
            tech = random.choice(tech_list)
            
            question_text = template["question"].format(tech=tech, role=job_role)
            options = [
                opt.format(tech=tech, role=job_role)
                for opt in template["options"]
            ]
        
        # Check for duplicates
        if question_text in used_questions:
            continue
        
        used_questions.add(question_text)
        
        # Shuffle options while tracking correct answer
        correct_answer = options[template["correct_idx"]]
        random.shuffle(options)
        
        questions.append({
            "question": question_text,
            "options": options,
            "correct_answer": correct_answer
        })
    
    # If we couldn't generate enough unique questions, fill with variations
    while len(questions) < num_questions:
        template = random.choice(templates)
        tech = random.choice(tech_list)
        
        # Add variation by including attempt number to ensure uniqueness
        question_text = template["question"].format(tech=tech, role=job_role)
        
        # If still duplicate, add a subtle variation
        if question_text in used_questions:
            question_text = template["question"].format(tech=tech, role=job_role) + f" (Scenario {len(questions) + 1})"
        
        used_questions.add(question_text)
        
        options = [
            opt.format(tech=tech, role=job_role)
            for opt in template["options"]
        ]
        
        correct_answer = options[template["correct_idx"]]
        random.shuffle(options)
        
        questions.append({
            "question": question_text,
            "options": options,
            "correct_answer": correct_answer
        })
    
    return questions

@app.route('/')
def index():
    """
    Serve the main application page.
    
    Returns:
        Rendered HTML template (index.html)
    """
    return render_template('index.html')

@app.route('/api/upload-document', methods=['POST'])
def upload_document():
    """
    Handle document upload and extract text content.
    
    Returns:
        JSON response with extracted_text and filename, or error message
    """
    # Check if file is present in request
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    
    # Check if file is selected
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    # Check if file type is allowed
    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type. Allowed types: .txt, .pdf, .docx"}), 400
    
    try:
        # Secure the filename
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Save the file
        file.save(file_path)
        
        # Extract text based on file type
        file_ext = filename.rsplit('.', 1)[1].lower()
        
        if file_ext == 'pdf':
            extracted_text = extract_text_from_pdf(file_path)
        elif file_ext == 'docx':
            extracted_text = extract_text_from_docx(file_path)
        elif file_ext == 'txt':
            extracted_text = extract_text_from_txt(file_path)
        else:
            return jsonify({"error": "Unsupported file type"}), 400
        
        # Clean up the uploaded file
        os.remove(file_path)
        
        return jsonify({
            "extracted_text": extracted_text,
            "filename": filename
        }), 200
        
    except Exception as e:
        # Clean up file if it exists
        if os.path.exists(file_path):
            os.remove(file_path)
        
        return jsonify({"error": f"Failed to extract text: {str(e)}"}), 500

@app.route('/api/generate-mcq', methods=['POST'])
def generate_mcq():
    """
    Generate MCQs based on job criteria and optional content source.
    
    Expected JSON body:
        {
            "job_role": str,
            "tech_stack": str,
            "experience_level": str,
            "num_questions": int,
            "content_source": str (optional),
            "content_type": str (optional, "url" or "text")
        }
    
    Returns:
        JSON response with questions list, or error message
    """
    # Handle malformed JSON
    try:
        data = request.get_json()
    except Exception:
        return jsonify({"error": "Malformed JSON in request body"}), 400
    
    # Check if data is None (no JSON body)
    if data is None:
        return jsonify({"error": "Request body must be JSON"}), 400
    
    # Validate required fields are present
    required_fields = ['job_role', 'tech_stack', 'experience_level', 'num_questions']
    missing_fields = [field for field in required_fields if field not in data or not data[field]]
    
    if missing_fields:
        return jsonify({
            "error": f"Missing required fields: {', '.join(missing_fields)}"
        }), 400
    
    # Extract parameters
    job_role = data['job_role']
    tech_stack = data['tech_stack']
    experience_level = data['experience_level']
    num_questions = data['num_questions']
    
    # Validate that string fields are not just whitespace
    if isinstance(job_role, str) and not job_role.strip():
        return jsonify({"error": "job_role cannot be empty or whitespace only"}), 400
    
    if isinstance(tech_stack, str) and not tech_stack.strip():
        return jsonify({"error": "tech_stack cannot be empty or whitespace only"}), 400
    
    if isinstance(experience_level, str) and not experience_level.strip():
        return jsonify({"error": "experience_level cannot be empty or whitespace only"}), 400
    content_source = data.get('content_source')
    content_type = data.get('content_type')
    
    # Validate experience_level
    valid_experience_levels = ['Fresher', 'Mid', 'Senior']
    if experience_level not in valid_experience_levels:
        return jsonify({
            "error": f"Invalid experience_level. Must be one of: {', '.join(valid_experience_levels)}"
        }), 400
    
    # Validate num_questions is a positive integer
    try:
        num_questions = int(num_questions)
        if num_questions <= 0:
            return jsonify({"error": "num_questions must be a positive integer"}), 400
    except (ValueError, TypeError):
        return jsonify({"error": "num_questions must be a valid integer"}), 400
    
    # Handle content extraction if content_type is "url"
    extracted_content = None
    if content_type == "url" and content_source:
        try:
            extracted_content = extract_text_from_url(content_source)
        except Exception as e:
            return jsonify({
                "error": f"Failed to extract content from URL: {str(e)}"
            }), 500
    elif content_source and content_type != "url":
        # If content_source is provided but not a URL, use it directly as text
        extracted_content = content_source
    
    # Generate MCQs
    try:
        questions = generate_mcqs(
            job_role=job_role,
            tech_stack=tech_stack,
            experience_level=experience_level,
            num_questions=num_questions,
            content_source=extracted_content
        )
        
        return jsonify({"questions": questions}), 200
        
    except Exception as e:
        return jsonify({
            "error": f"Failed to generate questions: {str(e)}"
        }), 500

if __name__ == '__main__':
    app.run(debug=True)
=======
# MCQ Generator Flask Application
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import os
import PyPDF2
from docx import Document
import requests
from bs4 import BeautifulSoup

# Initialize Flask application
app = Flask(__name__)

# Configure debug mode for development
app.config['DEBUG'] = True

# Configure file upload settings
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['ALLOWED_EXTENSIONS'] = {'txt', 'pdf', 'docx'}

# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def extract_text_from_pdf(file_path):
    """
    Extract text content from a PDF file.
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Extracted text as a string
        
    Raises:
        Exception: If PDF extraction fails
    """
    try:
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        
        if not text.strip():
            raise Exception("No text could be extracted from the PDF")
        
        return text.strip()
    except Exception as e:
        raise Exception(f"Failed to extract text from PDF: {str(e)}")

def extract_text_from_docx(file_path):
    """
    Extract text content from a DOCX file.
    
    Args:
        file_path: Path to the DOCX file
        
    Returns:
        Extracted text as a string
        
    Raises:
        Exception: If DOCX extraction fails
    """
    try:
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text += paragraph.text + "\n"
        
        if not text.strip():
            raise Exception("No text could be extracted from the DOCX file")
        
        return text.strip()
    except Exception as e:
        raise Exception(f"Failed to extract text from DOCX: {str(e)}")

def extract_text_from_txt(file_path):
    """
    Extract text content from a TXT file.
    
    Args:
        file_path: Path to the TXT file
        
    Returns:
        Extracted text as a string
        
    Raises:
        Exception: If TXT extraction fails
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            text = file.read()
        
        if not text.strip():
            raise Exception("The text file is empty")
        
        return text.strip()
    except UnicodeDecodeError:
        # Try with different encoding if UTF-8 fails
        try:
            with open(file_path, 'r', encoding='latin-1') as file:
                text = file.read()
            
            if not text.strip():
                raise Exception("The text file is empty")
            
            return text.strip()
        except Exception as e:
            raise Exception(f"Failed to extract text from TXT: {str(e)}")
    except Exception as e:
        raise Exception(f"Failed to extract text from TXT: {str(e)}")

def extract_text_from_url(url):
    """
    Extract text content from a website URL.
    
    Args:
        url: Website URL to fetch content from
        
    Returns:
        Extracted text as a string
        
    Raises:
        Exception: If URL fetching or parsing fails
    """
    try:
        # Add timeout to prevent hanging
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        # Parse HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "header", "footer"]):
            script.decompose()
        
        # Get text content
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        if not text.strip():
            raise Exception("No text could be extracted from the URL")
        
        return text.strip()
    except requests.exceptions.Timeout:
        raise Exception("Request timed out while fetching URL")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to fetch URL: {str(e)}")
    except Exception as e:
        raise Exception(f"Failed to extract text from URL: {str(e)}")

def generate_mcqs(job_role, tech_stack, experience_level, num_questions, content_source=None):
    """
    Generate multiple-choice questions based on job criteria and optional content source.
    
    Args:
        job_role: The job role (e.g., "Backend Developer")
        tech_stack: The technology stack (e.g., "Python, Flask, PostgreSQL")
        experience_level: Experience level - "Fresher", "Mid", or "Senior"
        num_questions: Number of questions to generate
        content_source: Optional text content to base questions on
        
    Returns:
        List of question dictionaries with 'question', 'options', and 'correct_answer' keys
    """
    import re
    import random
    
    questions = []
    used_questions = set()
    
    # Parse tech stack into individual technologies
    tech_list = [tech.strip() for tech in tech_stack.split(',')]
    
    # Extract key concepts from content source if provided
    content_concepts = []
    if content_source:
        # Extract meaningful words (longer than 3 characters, alphanumeric)
        words = re.findall(r'\b[A-Za-z]{4,}\b', content_source)
        # Get unique words and take most common ones
        word_freq = {}
        for word in words:
            word_lower = word.lower()
            if word_lower not in ['that', 'this', 'with', 'from', 'have', 'been', 'were', 'will', 'would', 'could', 'should']:
                word_freq[word_lower] = word_freq.get(word_lower, 0) + 1
        
        # Sort by frequency and take top concepts
        sorted_concepts = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        content_concepts = [concept for concept, _ in sorted_concepts[:20]]
        
        # If no meaningful concepts found, don't use content-based generation
        if not content_concepts:
            content_source = None
    
    # Question templates based on experience level
    if experience_level == "Fresher":
        templates = [
            {
                "question": "What is {tech} primarily used for in {role}?",
                "options": [
                    "{tech} is used for building web applications",
                    "{tech} is used for database management",
                    "{tech} is used for version control",
                    "{tech} is used for testing"
                ],
                "correct_idx": 0
            },
            {
                "question": "Which of the following is a key responsibility of a {role}?",
                "options": [
                    "Writing and maintaining code",
                    "Managing company finances",
                    "Designing marketing campaigns",
                    "Conducting sales meetings"
                ],
                "correct_idx": 0
            },
            {
                "question": "In {tech}, what does the basic syntax look like?",
                "options": [
                    "Simple and readable with clear structure",
                    "Complex with many special characters",
                    "Only uses binary code",
                    "Requires assembly language"
                ],
                "correct_idx": 0
            }
        ]
    elif experience_level == "Mid":
        templates = [
            {
                "question": "How would you optimize {tech} performance in a {role} project?",
                "options": [
                    "Use caching, indexing, and efficient algorithms",
                    "Add more servers without optimization",
                    "Ignore performance until production",
                    "Only focus on frontend optimization"
                ],
                "correct_idx": 0
            },
            {
                "question": "What design pattern is most suitable for {tech} in {role} work?",
                "options": [
                    "MVC or similar architectural patterns",
                    "No pattern needed",
                    "Only use procedural code",
                    "Random code organization"
                ],
                "correct_idx": 0
            },
            {
                "question": "How do you handle errors in {tech} applications?",
                "options": [
                    "Implement try-catch blocks and logging",
                    "Ignore all errors",
                    "Let the application crash",
                    "Only handle errors in production"
                ],
                "correct_idx": 0
            }
        ]
    else:  # Senior
        templates = [
            {
                "question": "How would you architect a scalable system using {tech} for a {role} team?",
                "options": [
                    "Use microservices, load balancing, and distributed systems",
                    "Build everything in a single monolithic application",
                    "Avoid any architectural planning",
                    "Copy existing systems without modification"
                ],
                "correct_idx": 0
            },
            {
                "question": "What are the trade-offs of using {tech} in an enterprise {role} environment?",
                "options": [
                    "Balance between performance, maintainability, and team expertise",
                    "No trade-offs exist",
                    "Always choose the newest technology",
                    "Ignore business requirements"
                ],
                "correct_idx": 0
            },
            {
                "question": "How would you mentor junior developers on {tech} best practices as a {role}?",
                "options": [
                    "Code reviews, pair programming, and documentation",
                    "Let them figure it out alone",
                    "Only criticize their work",
                    "Avoid any mentoring activities"
                ],
                "correct_idx": 0
            }
        ]
    
    # Content-based templates if content source is provided
    content_templates = []
    if content_concepts:
        content_templates = [
            {
                "question": "Based on the content, what is the significance of {concept}?",
                "options": [
                    "{concept} is a key concept discussed in the material",
                    "{concept} is not mentioned in the content",
                    "{concept} is only briefly referenced",
                    "{concept} is contradicted by the content"
                ],
                "correct_idx": 0
            },
            {
                "question": "How does {concept} relate to {tech} in the context of {role}?",
                "options": [
                    "{concept} is directly applicable to {tech} development",
                    "{concept} has no relation to {tech}",
                    "{concept} contradicts {tech} principles",
                    "{concept} is obsolete for {tech}"
                ],
                "correct_idx": 0
            }
        ]
    
    # Generate questions
    attempt_count = 0
    max_attempts = num_questions * 50  # Increased to handle more variations
    
    while len(questions) < num_questions and attempt_count < max_attempts:
        attempt_count += 1
        
        # Choose template source
        if content_concepts and random.random() < 0.6:  # 60% content-based if available
            template = random.choice(content_templates)
            tech = random.choice(tech_list)
            concept = random.choice(content_concepts)
            
            question_text = template["question"].format(
                concept=concept.capitalize(),
                tech=tech,
                role=job_role
            )
            options = [
                opt.format(concept=concept.capitalize(), tech=tech, role=job_role)
                for opt in template["options"]
            ]
        else:
            template = random.choice(templates)
            tech = random.choice(tech_list)
            
            question_text = template["question"].format(tech=tech, role=job_role)
            options = [
                opt.format(tech=tech, role=job_role)
                for opt in template["options"]
            ]
        
        # Check for duplicates
        if question_text in used_questions:
            continue
        
        used_questions.add(question_text)
        
        # Shuffle options while tracking correct answer
        correct_answer = options[template["correct_idx"]]
        random.shuffle(options)
        
        questions.append({
            "question": question_text,
            "options": options,
            "correct_answer": correct_answer
        })
    
    # If we couldn't generate enough unique questions, fill with variations
    while len(questions) < num_questions:
        template = random.choice(templates)
        tech = random.choice(tech_list)
        
        # Add variation by including attempt number to ensure uniqueness
        question_text = template["question"].format(tech=tech, role=job_role)
        
        # If still duplicate, add a subtle variation
        if question_text in used_questions:
            question_text = template["question"].format(tech=tech, role=job_role) + f" (Scenario {len(questions) + 1})"
        
        used_questions.add(question_text)
        
        options = [
            opt.format(tech=tech, role=job_role)
            for opt in template["options"]
        ]
        
        correct_answer = options[template["correct_idx"]]
        random.shuffle(options)
        
        questions.append({
            "question": question_text,
            "options": options,
            "correct_answer": correct_answer
        })
    
    return questions

@app.route('/')
def index():
    """
    Serve the main application page.
    
    Returns:
        Rendered HTML template (index.html)
    """
    return render_template('index.html')

@app.route('/api/upload-document', methods=['POST'])
def upload_document():
    """
    Handle document upload and extract text content.
    
    Returns:
        JSON response with extracted_text and filename, or error message
    """
    # Check if file is present in request
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    
    # Check if file is selected
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    # Check if file type is allowed
    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type. Allowed types: .txt, .pdf, .docx"}), 400
    
    try:
        # Secure the filename
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Save the file
        file.save(file_path)
        
        # Extract text based on file type
        file_ext = filename.rsplit('.', 1)[1].lower()
        
        if file_ext == 'pdf':
            extracted_text = extract_text_from_pdf(file_path)
        elif file_ext == 'docx':
            extracted_text = extract_text_from_docx(file_path)
        elif file_ext == 'txt':
            extracted_text = extract_text_from_txt(file_path)
        else:
            return jsonify({"error": "Unsupported file type"}), 400
        
        # Clean up the uploaded file
        os.remove(file_path)
        
        return jsonify({
            "extracted_text": extracted_text,
            "filename": filename
        }), 200
        
    except Exception as e:
        # Clean up file if it exists
        if os.path.exists(file_path):
            os.remove(file_path)
        
        return jsonify({"error": f"Failed to extract text: {str(e)}"}), 500

@app.route('/api/generate-mcq', methods=['POST'])
def generate_mcq():
    """
    Generate MCQs based on job criteria and optional content source.
    
    Expected JSON body:
        {
            "job_role": str,
            "tech_stack": str,
            "experience_level": str,
            "num_questions": int,
            "content_source": str (optional),
            "content_type": str (optional, "url" or "text")
        }
    
    Returns:
        JSON response with questions list, or error message
    """
    # Handle malformed JSON
    try:
        data = request.get_json()
    except Exception:
        return jsonify({"error": "Malformed JSON in request body"}), 400
    
    # Check if data is None (no JSON body)
    if data is None:
        return jsonify({"error": "Request body must be JSON"}), 400
    
    # Validate required fields are present
    required_fields = ['job_role', 'tech_stack', 'experience_level', 'num_questions']
    missing_fields = [field for field in required_fields if field not in data or not data[field]]
    
    if missing_fields:
        return jsonify({
            "error": f"Missing required fields: {', '.join(missing_fields)}"
        }), 400
    
    # Extract parameters
    job_role = data['job_role']
    tech_stack = data['tech_stack']
    experience_level = data['experience_level']
    num_questions = data['num_questions']
    
    # Validate that string fields are not just whitespace
    if isinstance(job_role, str) and not job_role.strip():
        return jsonify({"error": "job_role cannot be empty or whitespace only"}), 400
    
    if isinstance(tech_stack, str) and not tech_stack.strip():
        return jsonify({"error": "tech_stack cannot be empty or whitespace only"}), 400
    
    if isinstance(experience_level, str) and not experience_level.strip():
        return jsonify({"error": "experience_level cannot be empty or whitespace only"}), 400
    content_source = data.get('content_source')
    content_type = data.get('content_type')
    
    # Validate experience_level
    valid_experience_levels = ['Fresher', 'Mid', 'Senior']
    if experience_level not in valid_experience_levels:
        return jsonify({
            "error": f"Invalid experience_level. Must be one of: {', '.join(valid_experience_levels)}"
        }), 400
    
    # Validate num_questions is a positive integer
    try:
        num_questions = int(num_questions)
        if num_questions <= 0:
            return jsonify({"error": "num_questions must be a positive integer"}), 400
    except (ValueError, TypeError):
        return jsonify({"error": "num_questions must be a valid integer"}), 400
    
    # Handle content extraction if content_type is "url"
    extracted_content = None
    if content_type == "url" and content_source:
        try:
            extracted_content = extract_text_from_url(content_source)
        except Exception as e:
            return jsonify({
                "error": f"Failed to extract content from URL: {str(e)}"
            }), 500
    elif content_source and content_type != "url":
        # If content_source is provided but not a URL, use it directly as text
        extracted_content = content_source
    
    # Generate MCQs
    try:
        questions = generate_mcqs(
            job_role=job_role,
            tech_stack=tech_stack,
            experience_level=experience_level,
            num_questions=num_questions,
            content_source=extracted_content
        )
        
        return jsonify({"questions": questions}), 200
        
    except Exception as e:
        return jsonify({
            "error": f"Failed to generate questions: {str(e)}"
        }), 500

if __name__ == '__main__':
    app.run(debug=True)
>>>>>>> master
