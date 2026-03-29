from typing import Optional
import PyPDF2
import docx
import pdfplumber
import io


class DocumentParser:
    """Parse resume and job description documents from various formats"""
    
    @staticmethod
    def parse_text(text: str) -> str:
        """Parse plain text (already a string)"""
        return text.strip()
    
    @staticmethod
    def parse_pdf(file_bytes: bytes) -> str:
        """
        Parse PDF file to extract text
        Uses pdfplumber as primary, PyPDF2 as fallback
        """
        try:
            # Try pdfplumber first (better extraction)
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                text_parts = []
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                return "\n".join(text_parts)
        except Exception as e:
            # Fallback to PyPDF2
            try:
                pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
                text_parts = []
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                return "\n".join(text_parts)
            except Exception as e2:
                raise Exception(f"Failed to parse PDF with both libraries: {str(e)}, {str(e2)}")
    
    @staticmethod
    def parse_docx(file_bytes: bytes) -> str:
        """Parse DOCX file to extract text"""
        try:
            doc = docx.Document(io.BytesIO(file_bytes))
            text_parts = []
            
            # Extract paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text)
            
            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_text:
                        text_parts.append(row_text)
            
            return "\n".join(text_parts)
        except Exception as e:
            raise Exception(f"Failed to parse DOCX: {str(e)}")
    
    @staticmethod
    def parse_document(content: bytes, filename: str) -> str:
        """
        Parse document based on file extension
        
        Args:
            content: File content as bytes
            filename: Original filename with extension
        
        Returns:
            Extracted text content
        """
        extension = filename.lower().split('.')[-1]
        
        if extension == 'pdf':
            return DocumentParser.parse_pdf(content)
        elif extension in ['docx', 'doc']:
            return DocumentParser.parse_docx(content)
        elif extension == 'txt':
            return content.decode('utf-8')
        else:
            raise ValueError(f"Unsupported file format: {extension}")
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize extracted text"""
        # Remove excessive whitespace
        lines = [line.strip() for line in text.split('\n')]
        # Remove empty lines
        lines = [line for line in lines if line]
        # Join with single newlines
        return '\n'.join(lines)
