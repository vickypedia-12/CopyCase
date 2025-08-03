import os
from typing import Dict, Any
import fitz
import docx

class DocumentParser:
    @staticmethod
    def parse_document(file_path: str) -> str:
        if not file_path:
            raise ValueError("File path is missing or empty")
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
          
        _, file_extension = os.path.splitext(file_path)
        file_extension = file_extension.lower()
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if file_extension == '.pdf':
            return DocumentParser.parse_pdf(file_path)
        elif file_extension == '.docx':
            return DocumentParser.parse_docx(file_path)
        elif file_extension in ['.txt', '.py', '.json']:
            return DocumentParser.parse_txt(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")
        
    @staticmethod
    def parse_pdf(file_path: str) -> str:
        text = ""
       
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"PDF file not found: {file_path}")
            
        if os.path.getsize(file_path) == 0:
            raise ValueError(f"PDF file is empty: {file_path}")
        text = ""
        try:
            print(f"Attempting to parse PDF: {file_path}")
            with fitz.open(file_path) as doc:
                if doc is None:
                    raise ValueError(f"Failed to open PDF: {file_path}")
                    
                page_count = len(doc)
                print(f"PDF has {page_count} pages")
                
                for page_num in range(page_count):
                    page = doc.load_page(page_num)
                    if page:
                        page_text = page.get_text()
                        text += page_text

            if not text:
                print("Warning: No text extracted from PDF")
                return "No text content found in PDF"
                
            return text
        

        except fitz.FileDataError as e:
            raise Exception(f"Invalid PDF file format: {e}")
        except Exception as e:
            print(f"PDF parsing error: {e}")
            try:
                print("Trying alternative PDF parsing method...")
                with open(file_path, 'rb') as file:
                    pdf_data = file.read()
                
                mem_pdf = fitz.open("pdf", pdf_data)
                alt_text = ""
                for page in mem_pdf:
                    alt_text += page.get_text()
                mem_pdf.close()
                
                if alt_text:
                    return alt_text
                else:
                    return "PDF content could not be extracted."
            except Exception as alt_e:
                print(f"Alternative PDF parsing failed: {alt_e}")
                raise Exception(f"Error parsing PDF: {str(e)} (alt: {str(alt_e)})")
        
        

    @staticmethod
    def parse_docx(file_path: str) -> str:
        text = ""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"DOCX file not found: {file_path}")
                
        if os.path.getsize(file_path) == 0:
            raise ValueError(f"DOCX file is empty: {file_path}")
            
        text = ""
        try:
            doc = docx.Document(file_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
                
            if not text.strip():
                return "No text content found in document"
                
            return text
        
        except Exception as e:
            print(f"DOCX parsing error: {e}")
            raise Exception(f'Error parsing DOCX: {e}')
        
        

    @staticmethod
    def parse_txt(file_path: str) -> str:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Text file not found: {file_path}")
                
        if os.path.getsize(file_path) == 0:
            raise ValueError(f"Text file is empty: {file_path}")
            
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()
                if not text:
                    return "Empty text file"
                return text

        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='latin-1') as file:
                    text = file.read()
                    if not text:
                        return "Empty text file"
                    return text
            except Exception as e:
                print(f"Text file parsing error (latin-1): {e}")
                raise Exception(f"Error parsing text file with latin-1 encoding: {e}")
            
        except Exception as e:
            print(f"Text file parsing error: {e}")
            raise Exception(f"Error parsing text file: {e}")