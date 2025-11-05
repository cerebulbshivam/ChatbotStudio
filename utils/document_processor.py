import os
from typing import List, Dict, Any, Set
from pathlib import Path
from urllib.parse import urljoin, urlparse
import pandas as pd
from pypdf import PdfReader
from docx import Document as DocxDocument
from bs4 import BeautifulSoup
import requests
import json
import time
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import settings


class DocumentProcessor:
    """Process various document types and extract text"""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len,
        )
    
    def process_file(self, file_path: str, file_type: str) -> List[str]:
        """Process file based on type and return text chunks"""
        processors = {
            'pdf': self._process_pdf,
            'docx': self._process_docx,
            'doc': self._process_docx,
            'csv': self._process_csv,
            'xlsx': self._process_excel,
            'xls': self._process_excel,
            'json': self._process_json,
            'txt': self._process_text,
        }
        
        processor = processors.get(file_type.lower())
        if not processor:
            raise ValueError(f"Unsupported file type: {file_type}")
        
        text = processor(file_path)
        chunks = self.text_splitter.split_text(text)
        return chunks
    
    def _process_pdf(self, file_path: str) -> str:
        """Extract text from PDF"""
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    
    def _process_docx(self, file_path: str) -> str:
        """Extract text from DOCX"""
        doc = DocxDocument(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    
    def _process_csv(self, file_path: str) -> str:
        """Extract text from CSV"""
        df = pd.read_csv(file_path)
        # Convert dataframe to text representation
        text = df.to_string(index=False)
        return text
    
    def _process_excel(self, file_path: str) -> str:
        """Extract text from Excel"""
        df = pd.read_excel(file_path)
        text = df.to_string(index=False)
        return text
    
    def _process_json(self, file_path: str) -> str:
        """Extract text from JSON"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        # Convert JSON to formatted text
        text = json.dumps(data, indent=2)
        return text
    
    def _process_text(self, file_path: str) -> str:
        """Extract text from TXT"""
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        return text
    
    def process_website(self, url: str) -> str:
        """Extract text from a single website page"""
        try:
            # Headers to mimic a real browser and avoid 406 errors
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Cache-Control': 'max-age=0'
            }
            
            response = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
            response.raise_for_status()
            
            # Ensure we have text content
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Get text
            text = soup.get_text()
            
            # Clean up text
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = '\n'.join(chunk for chunk in chunks if chunk)
            
            return text
        except requests.exceptions.HTTPError as e:
            raise Exception(f"Failed to access website {url}: {e.response.status_code} {e.response.reason}. The website may be blocking automated requests.")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to connect to website {url}: {str(e)}")
        except Exception as e:
            raise Exception(f"Failed to process website {url}: {str(e)}")
    
    def get_links_from_page(self, url: str, base_domain: str) -> Set[str]:
        """Extract all internal links from a webpage"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            }
            
            response = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            links = set()
            
            # Find all anchor tags
            for anchor in soup.find_all('a', href=True):
                href = anchor['href']
                
                # Convert relative URLs to absolute
                absolute_url = urljoin(url, href)
                
                # Parse the URL
                parsed = urlparse(absolute_url)
                
                # Only include links from the same domain
                if parsed.netloc == base_domain:
                    # Remove fragments and query parameters for cleaner URLs
                    clean_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
                    
                    # Avoid duplicate URLs with trailing slashes
                    clean_url = clean_url.rstrip('/')
                    
                    # Skip non-HTML content
                    if not any(clean_url.endswith(ext) for ext in ['.pdf', '.jpg', '.png', '.gif', '.css', '.js', '.zip', '.xml']):
                        links.add(clean_url)
            
            return links
        except Exception as e:
            print(f"Error extracting links from {url}: {e}")
            return set()
    
    def crawl_website(self, start_url: str, max_pages: int = 50, delay: float = 1.0, task_id: str = None) -> Dict[str, str]:
        """
        Crawl entire website starting from a URL
        
        Args:
            start_url: Starting URL (e.g., https://www.cerebulb.com/)
            max_pages: Maximum number of pages to crawl (default: 50)
            delay: Delay between requests in seconds (default: 1.0)
        
        Returns:
            Dictionary mapping URLs to their extracted text content
        """
        # Parse the starting URL to get the base domain
        parsed_start = urlparse(start_url)
        base_domain = parsed_start.netloc
        
        # Initialize tracking sets
        visited_urls: Set[str] = set()
        urls_to_visit: Set[str] = {start_url.rstrip('/')}
        url_content: Dict[str, str] = {}
        
        print(f"🕷️ Starting website crawl: {start_url}")
        print(f"📊 Max pages: {max_pages}, Delay: {delay}s")
        
        while urls_to_visit and len(visited_urls) < max_pages:
            # Check if task is cancelled
            if task_id:
                from utils.task_manager import task_manager
                if task_manager.is_cancelled(task_id):
                    print(f"🛑 Crawl cancelled by user")
                    break
            
            # Get next URL to visit
            current_url = urls_to_visit.pop()
            
            # Skip if already visited
            if current_url in visited_urls:
                continue
            
            print(f"📄 Crawling [{len(visited_urls) + 1}/{max_pages}]: {current_url}")
            
            try:
                # Extract text content
                text_content = self.process_website(current_url)
                url_content[current_url] = text_content
                
                # Mark as visited
                visited_urls.add(current_url)
                
                # Find new links on this page
                new_links = self.get_links_from_page(current_url, base_domain)
                
                # Add unvisited links to queue
                for link in new_links:
                    if link not in visited_urls and link not in urls_to_visit:
                        urls_to_visit.add(link)
                
                # Be polite - delay between requests
                time.sleep(delay)
                
            except Exception as e:
                print(f"⚠️ Error crawling {current_url}: {e}")
                visited_urls.add(current_url)  # Mark as visited to avoid retry loops
                continue
        
        print(f"\n✅ Crawl complete! Processed {len(url_content)} pages")
        print(f"📚 Pages crawled:")
        for url in sorted(url_content.keys()):
            print(f"  - {url}")
        
        return url_content
    
    def chunk_text(self, text: str) -> List[str]:
        """Split text into chunks"""
        return self.text_splitter.split_text(text)
