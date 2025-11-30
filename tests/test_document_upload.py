<<<<<<< HEAD
"""
Unit tests for document upload endpoint.
Tests Requirements: 8.1, 8.5, 8.6
"""
import unittest
import os
import tempfile
import sys
from io import BytesIO

# Add parent directory to path to import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from docx import Document
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter


class TestDocumentUploadEndpoint(unittest.TestCase):
    """Unit tests for /api/upload-document endpoint."""
    
    def setUp(self):
        """Set up test client and temporary directory."""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        self.temp_dir = tempfile.mkdtemp()
        
        # Override upload folder for testing
        self.original_upload_folder = self.app.config['UPLOAD_FOLDER']
        self.app.config['UPLOAD_FOLDER'] = self.temp_dir
    
    def tearDown(self):
        """Clean up temporary files."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
        
        # Restore original upload folder
        self.app.config['UPLOAD_FOLDER'] = self.original_upload_folder
    
    def test_valid_txt_file_upload_returns_extracted_text(self):
        """
        Test that uploading a valid .txt file returns extracted text.
        Requirements: 8.1, 8.6
        """
        # Create test text content
        test_content = "This is a test document with some content."
        
        # Create file-like object
        data = {
            'file': (BytesIO(test_content.encode('utf-8')), 'test.txt')
        }
        
        # Make request
        response = self.client.post('/api/upload-document', 
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response
        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        self.assertIn('extracted_text', json_data)
        self.assertIn('filename', json_data)
        self.assertEqual(json_data['filename'], 'test.txt')
        self.assertIn('test document', json_data['extracted_text'])
    
    def test_valid_pdf_file_upload_returns_extracted_text(self):
        """
        Test that uploading a valid .pdf file returns extracted text.
        Requirements: 8.1, 8.6
        """
        # Create a PDF file in memory
        pdf_buffer = BytesIO()
        c = canvas.Canvas(pdf_buffer, pagesize=letter)
        c.drawString(100, 750, "This is a test PDF document.")
        c.save()
        pdf_buffer.seek(0)
        
        # Create file-like object
        data = {
            'file': (pdf_buffer, 'test.pdf')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response
        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        self.assertIn('extracted_text', json_data)
        self.assertIn('filename', json_data)
        self.assertEqual(json_data['filename'], 'test.pdf')
        self.assertIn('test PDF document', json_data['extracted_text'])
    
    def test_valid_docx_file_upload_returns_extracted_text(self):
        """
        Test that uploading a valid .docx file returns extracted text.
        Requirements: 8.1, 8.6
        """
        # Create a DOCX file in memory
        doc = Document()
        doc.add_paragraph("This is a test DOCX document.")
        
        docx_buffer = BytesIO()
        doc.save(docx_buffer)
        docx_buffer.seek(0)
        
        # Create file-like object
        data = {
            'file': (docx_buffer, 'test.docx')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response
        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        self.assertIn('extracted_text', json_data)
        self.assertIn('filename', json_data)
        self.assertEqual(json_data['filename'], 'test.docx')
        self.assertIn('test DOCX document', json_data['extracted_text'])
    
    def test_invalid_file_type_returns_400(self):
        """
        Test that uploading an invalid file type returns 400 error.
        Requirements: 8.5, 8.6
        """
        # Create file with invalid extension
        data = {
            'file': (BytesIO(b"test content"), 'test.exe')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response
        self.assertEqual(response.status_code, 400)
        json_data = response.get_json()
        self.assertIn('error', json_data)
        self.assertIn('Invalid file type', json_data['error'])
    
    def test_no_file_provided_returns_400(self):
        """
        Test that not providing a file returns 400 error.
        Requirements: 8.5
        """
        # Make request without file
        response = self.client.post('/api/upload-document',
                                   data={},
                                   content_type='multipart/form-data')
        
        # Verify response
        self.assertEqual(response.status_code, 400)
        json_data = response.get_json()
        self.assertIn('error', json_data)
        self.assertIn('No file provided', json_data['error'])
    
    def test_empty_filename_returns_400(self):
        """
        Test that providing an empty filename returns 400 error.
        Requirements: 8.5
        """
        # Create file with empty filename
        data = {
            'file': (BytesIO(b"test content"), '')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response
        self.assertEqual(response.status_code, 400)
        json_data = response.get_json()
        self.assertIn('error', json_data)
        self.assertIn('No file selected', json_data['error'])
    
    def test_file_size_limit_enforcement(self):
        """
        Test that file size limit is enforced (max 10MB).
        Requirements: 8.5
        """
        # Create a file larger than 10MB
        large_content = b"x" * (11 * 1024 * 1024)  # 11MB
        
        data = {
            'file': (BytesIO(large_content), 'large_file.txt')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response - Flask should return 413 for request entity too large
        self.assertEqual(response.status_code, 413)
    
    def test_extraction_failure_handling_empty_pdf(self):
        """
        Test that extraction failure is handled properly for empty PDF.
        Requirements: 8.5
        """
        # Create an empty PDF (will fail extraction)
        pdf_buffer = BytesIO()
        c = canvas.Canvas(pdf_buffer, pagesize=letter)
        # Don't add any text
        c.save()
        pdf_buffer.seek(0)
        
        data = {
            'file': (pdf_buffer, 'empty.pdf')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response - should return 500 with error message
        self.assertEqual(response.status_code, 500)
        json_data = response.get_json()
        self.assertIn('error', json_data)
        self.assertIn('Failed to extract text', json_data['error'])
    
    def test_extraction_failure_handling_empty_txt(self):
        """
        Test that extraction failure is handled properly for empty text file.
        Requirements: 8.5
        """
        # Create empty text file
        data = {
            'file': (BytesIO(b""), 'empty.txt')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response - should return 500 with error message
        self.assertEqual(response.status_code, 500)
        json_data = response.get_json()
        self.assertIn('error', json_data)
        self.assertIn('Failed to extract text', json_data['error'])
    
    def test_extraction_failure_handling_corrupted_file(self):
        """
        Test that extraction failure is handled properly for corrupted files.
        Requirements: 8.5
        """
        # Create corrupted PDF (just random bytes with .pdf extension)
        data = {
            'file': (BytesIO(b"not a real pdf file"), 'corrupted.pdf')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response - should return 500 with error message
        self.assertEqual(response.status_code, 500)
        json_data = response.get_json()
        self.assertIn('error', json_data)
        self.assertIn('Failed to extract text', json_data['error'])


if __name__ == '__main__':
    unittest.main()
=======
"""
Unit tests for document upload endpoint.
Tests Requirements: 8.1, 8.5, 8.6
"""
import unittest
import os
import tempfile
import sys
from io import BytesIO

# Add parent directory to path to import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from docx import Document
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter


class TestDocumentUploadEndpoint(unittest.TestCase):
    """Unit tests for /api/upload-document endpoint."""
    
    def setUp(self):
        """Set up test client and temporary directory."""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        self.temp_dir = tempfile.mkdtemp()
        
        # Override upload folder for testing
        self.original_upload_folder = self.app.config['UPLOAD_FOLDER']
        self.app.config['UPLOAD_FOLDER'] = self.temp_dir
    
    def tearDown(self):
        """Clean up temporary files."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
        
        # Restore original upload folder
        self.app.config['UPLOAD_FOLDER'] = self.original_upload_folder
    
    def test_valid_txt_file_upload_returns_extracted_text(self):
        """
        Test that uploading a valid .txt file returns extracted text.
        Requirements: 8.1, 8.6
        """
        # Create test text content
        test_content = "This is a test document with some content."
        
        # Create file-like object
        data = {
            'file': (BytesIO(test_content.encode('utf-8')), 'test.txt')
        }
        
        # Make request
        response = self.client.post('/api/upload-document', 
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response
        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        self.assertIn('extracted_text', json_data)
        self.assertIn('filename', json_data)
        self.assertEqual(json_data['filename'], 'test.txt')
        self.assertIn('test document', json_data['extracted_text'])
    
    def test_valid_pdf_file_upload_returns_extracted_text(self):
        """
        Test that uploading a valid .pdf file returns extracted text.
        Requirements: 8.1, 8.6
        """
        # Create a PDF file in memory
        pdf_buffer = BytesIO()
        c = canvas.Canvas(pdf_buffer, pagesize=letter)
        c.drawString(100, 750, "This is a test PDF document.")
        c.save()
        pdf_buffer.seek(0)
        
        # Create file-like object
        data = {
            'file': (pdf_buffer, 'test.pdf')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response
        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        self.assertIn('extracted_text', json_data)
        self.assertIn('filename', json_data)
        self.assertEqual(json_data['filename'], 'test.pdf')
        self.assertIn('test PDF document', json_data['extracted_text'])
    
    def test_valid_docx_file_upload_returns_extracted_text(self):
        """
        Test that uploading a valid .docx file returns extracted text.
        Requirements: 8.1, 8.6
        """
        # Create a DOCX file in memory
        doc = Document()
        doc.add_paragraph("This is a test DOCX document.")
        
        docx_buffer = BytesIO()
        doc.save(docx_buffer)
        docx_buffer.seek(0)
        
        # Create file-like object
        data = {
            'file': (docx_buffer, 'test.docx')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response
        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        self.assertIn('extracted_text', json_data)
        self.assertIn('filename', json_data)
        self.assertEqual(json_data['filename'], 'test.docx')
        self.assertIn('test DOCX document', json_data['extracted_text'])
    
    def test_invalid_file_type_returns_400(self):
        """
        Test that uploading an invalid file type returns 400 error.
        Requirements: 8.5, 8.6
        """
        # Create file with invalid extension
        data = {
            'file': (BytesIO(b"test content"), 'test.exe')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response
        self.assertEqual(response.status_code, 400)
        json_data = response.get_json()
        self.assertIn('error', json_data)
        self.assertIn('Invalid file type', json_data['error'])
    
    def test_no_file_provided_returns_400(self):
        """
        Test that not providing a file returns 400 error.
        Requirements: 8.5
        """
        # Make request without file
        response = self.client.post('/api/upload-document',
                                   data={},
                                   content_type='multipart/form-data')
        
        # Verify response
        self.assertEqual(response.status_code, 400)
        json_data = response.get_json()
        self.assertIn('error', json_data)
        self.assertIn('No file provided', json_data['error'])
    
    def test_empty_filename_returns_400(self):
        """
        Test that providing an empty filename returns 400 error.
        Requirements: 8.5
        """
        # Create file with empty filename
        data = {
            'file': (BytesIO(b"test content"), '')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response
        self.assertEqual(response.status_code, 400)
        json_data = response.get_json()
        self.assertIn('error', json_data)
        self.assertIn('No file selected', json_data['error'])
    
    def test_file_size_limit_enforcement(self):
        """
        Test that file size limit is enforced (max 10MB).
        Requirements: 8.5
        """
        # Create a file larger than 10MB
        large_content = b"x" * (11 * 1024 * 1024)  # 11MB
        
        data = {
            'file': (BytesIO(large_content), 'large_file.txt')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response - Flask should return 413 for request entity too large
        self.assertEqual(response.status_code, 413)
    
    def test_extraction_failure_handling_empty_pdf(self):
        """
        Test that extraction failure is handled properly for empty PDF.
        Requirements: 8.5
        """
        # Create an empty PDF (will fail extraction)
        pdf_buffer = BytesIO()
        c = canvas.Canvas(pdf_buffer, pagesize=letter)
        # Don't add any text
        c.save()
        pdf_buffer.seek(0)
        
        data = {
            'file': (pdf_buffer, 'empty.pdf')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response - should return 500 with error message
        self.assertEqual(response.status_code, 500)
        json_data = response.get_json()
        self.assertIn('error', json_data)
        self.assertIn('Failed to extract text', json_data['error'])
    
    def test_extraction_failure_handling_empty_txt(self):
        """
        Test that extraction failure is handled properly for empty text file.
        Requirements: 8.5
        """
        # Create empty text file
        data = {
            'file': (BytesIO(b""), 'empty.txt')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response - should return 500 with error message
        self.assertEqual(response.status_code, 500)
        json_data = response.get_json()
        self.assertIn('error', json_data)
        self.assertIn('Failed to extract text', json_data['error'])
    
    def test_extraction_failure_handling_corrupted_file(self):
        """
        Test that extraction failure is handled properly for corrupted files.
        Requirements: 8.5
        """
        # Create corrupted PDF (just random bytes with .pdf extension)
        data = {
            'file': (BytesIO(b"not a real pdf file"), 'corrupted.pdf')
        }
        
        # Make request
        response = self.client.post('/api/upload-document',
                                   data=data,
                                   content_type='multipart/form-data')
        
        # Verify response - should return 500 with error message
        self.assertEqual(response.status_code, 500)
        json_data = response.get_json()
        self.assertIn('error', json_data)
        self.assertIn('Failed to extract text', json_data['error'])


if __name__ == '__main__':
    unittest.main()
>>>>>>> master
