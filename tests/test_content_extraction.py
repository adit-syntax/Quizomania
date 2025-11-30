<<<<<<< HEAD
"""
Property-based tests for content extraction functions.
"""
import unittest
import os
import tempfile
from hypothesis import given, strategies as st, settings
from PyPDF2 import PdfWriter, PdfReader
from docx import Document
import sys
from unittest.mock import patch, Mock

# Add parent directory to path to import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import extract_text_from_pdf, extract_text_from_docx, extract_text_from_txt, extract_text_from_url


class TestContentExtraction(unittest.TestCase):
    """Test content extraction functions with property-based testing."""
    
    def setUp(self):
        """Set up temporary directory for test files."""
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up temporary files."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    # Feature: mcq-generator, Property 15: Document text extraction
    # Validates: Requirements 8.1
    @given(text_content=st.text(min_size=1, max_size=500).filter(lambda x: x.strip()))
    @settings(max_examples=100)
    def test_txt_extraction_returns_non_empty(self, text_content):
        """
        Property 15: Document text extraction
        For any valid text file with non-empty content, 
        the extraction function should return non-empty text content.
        """
        # Create a temporary text file
        txt_path = os.path.join(self.temp_dir, 'test.txt')
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(text_content)
        
        # Extract text
        extracted = extract_text_from_txt(txt_path)
        
        # Verify non-empty result
        self.assertTrue(len(extracted) > 0, "Extracted text should be non-empty")
        self.assertIsInstance(extracted, str, "Extracted text should be a string")
    
    # Feature: mcq-generator, Property 15: Document text extraction
    # Validates: Requirements 8.1
    @given(text_content=st.text(
        alphabet=st.characters(blacklist_categories=('Cc', 'Cs')),
        min_size=1, 
        max_size=500
    ).filter(lambda x: x.strip()))
    @settings(max_examples=100)
    def test_docx_extraction_returns_non_empty(self, text_content):
        """
        Property 15: Document text extraction
        For any valid DOCX file with non-empty content,
        the extraction function should return non-empty text content.
        Note: DOCX files require XML-compatible text (no control characters).
        """
        # Create a temporary DOCX file
        docx_path = os.path.join(self.temp_dir, 'test.docx')
        doc = Document()
        doc.add_paragraph(text_content)
        doc.save(docx_path)
        
        # Extract text
        extracted = extract_text_from_docx(docx_path)
        
        # Verify non-empty result
        self.assertTrue(len(extracted) > 0, "Extracted text should be non-empty")
        self.assertIsInstance(extracted, str, "Extracted text should be a string")
    
    # Feature: mcq-generator, Property 15: Document text extraction
    # Validates: Requirements 8.1
    @given(text_content=st.text(
        alphabet=st.characters(blacklist_categories=('Cc', 'Cs')),
        min_size=1, 
        max_size=500
    ).filter(lambda x: x.strip()))
    @settings(max_examples=100, deadline=None)
    def test_pdf_extraction_returns_non_empty(self, text_content):
        """
        Property 15: Document text extraction
        For any valid PDF file with non-empty content,
        the extraction function should return non-empty text content.
        """
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        # Create a temporary PDF file with text content
        pdf_path = os.path.join(self.temp_dir, 'test.pdf')
        c = canvas.Canvas(pdf_path, pagesize=letter)
        
        # Split text into lines to avoid overflow
        y_position = 750
        for line in text_content.split('\n')[:20]:  # Limit to 20 lines
            if line.strip():
                c.drawString(100, y_position, line[:80])  # Limit line length
                y_position -= 20
                if y_position < 100:
                    c.showPage()
                    y_position = 750
        
        c.save()
        
        # Extract text
        extracted = extract_text_from_pdf(pdf_path)
        
        # Verify non-empty result
        self.assertTrue(len(extracted) > 0, "Extracted text should be non-empty")
        self.assertIsInstance(extracted, str, "Extracted text should be a string")
    
    # Feature: mcq-generator, Property 16: URL text extraction
    # Validates: Requirements 8.2
    @given(
        text_content=st.text(min_size=1, max_size=500).filter(lambda x: x.strip()),
        url=st.from_regex(r'https?://[a-z0-9]+\.[a-z]{2,}', fullmatch=True)
    )
    @settings(max_examples=100, deadline=None)
    def test_url_extraction_returns_non_empty(self, text_content, url):
        """
        Property 16: URL text extraction
        For any valid website URL that returns HTML with text content,
        the extraction function should return non-empty text content.
        """
        # Create mock HTML response
        html_content = f"""
        <html>
            <head><title>Test Page</title></head>
            <body>
                <p>{text_content}</p>
            </body>
        </html>
        """
        
        # Mock the requests.get call
        with patch('app.requests.get') as mock_get:
            mock_response = Mock()
            mock_response.content = html_content.encode('utf-8')
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response
            
            # Extract text
            extracted = extract_text_from_url(url)
            
            # Verify non-empty result
            self.assertTrue(len(extracted) > 0, "Extracted text should be non-empty")
            self.assertIsInstance(extracted, str, "Extracted text should be a string")
            # Verify the mock was called with the URL
            mock_get.assert_called_once_with(url, timeout=10)


if __name__ == '__main__':
    unittest.main()
=======
"""
Property-based tests for content extraction functions.
"""
import unittest
import os
import tempfile
from hypothesis import given, strategies as st, settings
from PyPDF2 import PdfWriter, PdfReader
from docx import Document
import sys
from unittest.mock import patch, Mock

# Add parent directory to path to import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import extract_text_from_pdf, extract_text_from_docx, extract_text_from_txt, extract_text_from_url


class TestContentExtraction(unittest.TestCase):
    """Test content extraction functions with property-based testing."""
    
    def setUp(self):
        """Set up temporary directory for test files."""
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up temporary files."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    # Feature: mcq-generator, Property 15: Document text extraction
    # Validates: Requirements 8.1
    @given(text_content=st.text(min_size=1, max_size=500).filter(lambda x: x.strip()))
    @settings(max_examples=100)
    def test_txt_extraction_returns_non_empty(self, text_content):
        """
        Property 15: Document text extraction
        For any valid text file with non-empty content, 
        the extraction function should return non-empty text content.
        """
        # Create a temporary text file
        txt_path = os.path.join(self.temp_dir, 'test.txt')
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(text_content)
        
        # Extract text
        extracted = extract_text_from_txt(txt_path)
        
        # Verify non-empty result
        self.assertTrue(len(extracted) > 0, "Extracted text should be non-empty")
        self.assertIsInstance(extracted, str, "Extracted text should be a string")
    
    # Feature: mcq-generator, Property 15: Document text extraction
    # Validates: Requirements 8.1
    @given(text_content=st.text(
        alphabet=st.characters(blacklist_categories=('Cc', 'Cs')),
        min_size=1, 
        max_size=500
    ).filter(lambda x: x.strip()))
    @settings(max_examples=100)
    def test_docx_extraction_returns_non_empty(self, text_content):
        """
        Property 15: Document text extraction
        For any valid DOCX file with non-empty content,
        the extraction function should return non-empty text content.
        Note: DOCX files require XML-compatible text (no control characters).
        """
        # Create a temporary DOCX file
        docx_path = os.path.join(self.temp_dir, 'test.docx')
        doc = Document()
        doc.add_paragraph(text_content)
        doc.save(docx_path)
        
        # Extract text
        extracted = extract_text_from_docx(docx_path)
        
        # Verify non-empty result
        self.assertTrue(len(extracted) > 0, "Extracted text should be non-empty")
        self.assertIsInstance(extracted, str, "Extracted text should be a string")
    
    # Feature: mcq-generator, Property 15: Document text extraction
    # Validates: Requirements 8.1
    @given(text_content=st.text(
        alphabet=st.characters(blacklist_categories=('Cc', 'Cs')),
        min_size=1, 
        max_size=500
    ).filter(lambda x: x.strip()))
    @settings(max_examples=100, deadline=None)
    def test_pdf_extraction_returns_non_empty(self, text_content):
        """
        Property 15: Document text extraction
        For any valid PDF file with non-empty content,
        the extraction function should return non-empty text content.
        """
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        # Create a temporary PDF file with text content
        pdf_path = os.path.join(self.temp_dir, 'test.pdf')
        c = canvas.Canvas(pdf_path, pagesize=letter)
        
        # Split text into lines to avoid overflow
        y_position = 750
        for line in text_content.split('\n')[:20]:  # Limit to 20 lines
            if line.strip():
                c.drawString(100, y_position, line[:80])  # Limit line length
                y_position -= 20
                if y_position < 100:
                    c.showPage()
                    y_position = 750
        
        c.save()
        
        # Extract text
        extracted = extract_text_from_pdf(pdf_path)
        
        # Verify non-empty result
        self.assertTrue(len(extracted) > 0, "Extracted text should be non-empty")
        self.assertIsInstance(extracted, str, "Extracted text should be a string")
    
    # Feature: mcq-generator, Property 16: URL text extraction
    # Validates: Requirements 8.2
    @given(
        text_content=st.text(min_size=1, max_size=500).filter(lambda x: x.strip()),
        url=st.from_regex(r'https?://[a-z0-9]+\.[a-z]{2,}', fullmatch=True)
    )
    @settings(max_examples=100, deadline=None)
    def test_url_extraction_returns_non_empty(self, text_content, url):
        """
        Property 16: URL text extraction
        For any valid website URL that returns HTML with text content,
        the extraction function should return non-empty text content.
        """
        # Create mock HTML response
        html_content = f"""
        <html>
            <head><title>Test Page</title></head>
            <body>
                <p>{text_content}</p>
            </body>
        </html>
        """
        
        # Mock the requests.get call
        with patch('app.requests.get') as mock_get:
            mock_response = Mock()
            mock_response.content = html_content.encode('utf-8')
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response
            
            # Extract text
            extracted = extract_text_from_url(url)
            
            # Verify non-empty result
            self.assertTrue(len(extracted) > 0, "Extracted text should be non-empty")
            self.assertIsInstance(extracted, str, "Extracted text should be a string")
            # Verify the mock was called with the URL
            mock_get.assert_called_once_with(url, timeout=10)


if __name__ == '__main__':
    unittest.main()
>>>>>>> master
