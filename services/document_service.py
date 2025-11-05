import os
import shutil
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import UploadFile
from models import Document, Chatbot
from config import settings
from utils.document_processor import DocumentProcessor
from utils.vector_store import VectorStoreManager


class DocumentService:
    """Service for managing document operations"""
    
    def __init__(self):
        self.processor = DocumentProcessor()
        self.vector_store = VectorStoreManager()
    
    async def upload_document(
        self, 
        db: Session, 
        chatbot_id: int, 
        file: UploadFile,
        task_id: str = None
    ) -> Document:
        """Upload and process a document"""
        
        # Verify chatbot exists
        chatbot = db.query(Chatbot).filter(Chatbot.id == chatbot_id).first()
        if not chatbot:
            raise ValueError("Chatbot not found")
        
        # Create upload directory for this chatbot
        upload_dir = os.path.join(settings.UPLOAD_DIR, chatbot.bot_id)
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save file
        file_extension = file.filename.split('.')[-1].lower()
        file_path = os.path.join(upload_dir, file.filename)
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        file_size = os.path.getsize(file_path)
        
        # Create document record
        document = Document(
            chatbot_id=chatbot_id,
            filename=file.filename,
            file_path=file_path,
            file_type=file_extension,
            file_size=file_size,
            status="pending"
        )
        
        db.add(document)
        db.commit()
        db.refresh(document)
        
        # Process document asynchronously (in real app, use Celery)
        try:
            self._process_document(db, document, chatbot.bot_id, task_id)
        except Exception as e:
            document.status = "failed"
            document.error_message = str(e)
            db.commit()
        
        return document
    
    def _process_document(self, db: Session, document: Document, bot_id: str, task_id: str = None):
        """Process document and add to vector store"""
        document.status = "processing"
        db.commit()
        
        try:
            print(f"\n📝 Processing document: {document.filename}")
            print(f"   File path: {document.file_path}")
            print(f"   File type: {document.file_type}")
            print(f"   Bot ID: {bot_id}")
            
            # Check if cancelled before processing
            if task_id:
                from utils.task_manager import task_manager
                if task_manager.is_cancelled(task_id):
                    raise Exception("Processing cancelled")
            
            # Extract text chunks
            chunks = self.processor.process_file(document.file_path, document.file_type)
            print(f"   ✅ Extracted {len(chunks)} chunks from document")
            
            # Check if cancelled after extraction
            if task_id and task_manager.is_cancelled(task_id):
                raise Exception("Processing cancelled")
            
            if not chunks:
                raise ValueError("No text could be extracted from the document")
            
            # Prepare metadata
            metadatas = [{
                "source": document.filename,
                "document_id": document.id,
                "chunk_index": i
            } for i in range(len(chunks))]
            
            # Add to vector store
            print(f"   Adding {len(chunks)} chunks to vector store...")
            self.vector_store.add_documents(bot_id, chunks, metadatas)
            print(f"   ✅ Successfully added to vector store")
            
            # Update document status
            document.status = "completed"
            document.chunks_count = len(chunks)
            document.processed_at = datetime.utcnow()
            db.commit()
            
            print(f"   🎉 Document processing complete!\n")
            
        except Exception as e:
            print(f"   ❌ Error processing document: {e}\n")
            document.status = "failed"
            document.error_message = str(e)
            db.commit()
            raise e
    
    def get_documents(self, db: Session, chatbot_id: int) -> List[Document]:
        """Get all documents for a chatbot"""
        return db.query(Document).filter(Document.chatbot_id == chatbot_id).all()
    
    def delete_document(self, db: Session, document_id: int) -> bool:
        """Delete a document and remove its vectors from the store"""
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            return False
        
        # Get the chatbot to access bot_id
        chatbot = db.query(Chatbot).filter(Chatbot.id == document.chatbot_id).first()
        if not chatbot:
            print(f"⚠️  Chatbot not found for document {document_id}")
            return False
        
        print(f"\n🗑️  Deleting document: {document.filename}")
        print(f"   Document ID: {document.id}")
        print(f"   Chunks: {document.chunks_count}")
        
        # Delete file
        if os.path.exists(document.file_path):
            os.remove(document.file_path)
            print(f"   ✅ File deleted from disk")
        
        # Rebuild vector store without this document
        try:
            print(f"   Rebuilding vector store without this document...")
            self._rebuild_vector_store_without_document(db, chatbot.bot_id, document.id)
            print(f"   ✅ Vector store updated")
        except Exception as e:
            print(f"   ⚠️  Failed to update vector store: {e}")
            # Continue with deletion anyway
        
        # Delete from database
        db.delete(document)
        db.commit()
        
        print(f"   🎉 Document deleted successfully!\n")
        return True
    
    def _rebuild_vector_store_without_document(self, db: Session, bot_id: str, excluded_document_id: int):
        """Rebuild vector store excluding a specific document"""
        # Get all remaining documents for this chatbot
        chatbot = db.query(Chatbot).filter(Chatbot.bot_id == bot_id).first()
        if not chatbot:
            return
        
        documents = db.query(Document).filter(
            Document.chatbot_id == chatbot.id,
            Document.id != excluded_document_id,
            Document.status == "completed"
        ).all()
        
        # Delete the old vector store
        self.vector_store.delete_vector_store(bot_id)
        
        # Re-add all remaining documents
        for doc in documents:
            try:
                # Re-process each document
                chunks = self.processor.process_file(doc.file_path, doc.file_type)
                metadatas = [{
                    "source": doc.filename,
                    "document_id": doc.id,
                    "chunk_index": i
                } for i in range(len(chunks))]
                
                self.vector_store.add_documents(bot_id, chunks, metadatas)
            except Exception as e:
                print(f"     Warning: Failed to re-add document {doc.filename}: {e}")
        
        # Also re-add website sources
        from models import WebsiteSource
        website_sources = db.query(WebsiteSource).filter(
            WebsiteSource.chatbot_id == chatbot.id,
            WebsiteSource.status == "completed"
        ).all()
        
        for ws in website_sources:
            try:
                # Re-crawl is expensive, so we skip websites
                # In production, you'd want to cache the content
                print(f"     Note: Website {ws.url} needs manual re-crawl if needed")
            except Exception as e:
                print(f"     Warning: Issue with website {ws.url}: {e}")
    
    async def process_website(self, db: Session, chatbot_id: int, url: str, crawl_entire_site: bool = True, max_pages: int = 50, task_id: str = None) -> bool:
        """
        Process website URL and add to knowledge base
        
        Args:
            db: Database session
            chatbot_id: ID of the chatbot
            url: Starting URL to crawl
            crawl_entire_site: If True, crawls all pages; if False, only the single URL (default: True)
            max_pages: Maximum number of pages to crawl (default: 50)
        """
        from models import WebsiteSource
        
        chatbot = db.query(Chatbot).filter(Chatbot.id == chatbot_id).first()
        if not chatbot:
            raise ValueError("Chatbot not found")
        
        # Create website source record
        website_source = WebsiteSource(
            chatbot_id=chatbot_id,
            url=url,
            status="processing"
        )
        db.add(website_source)
        db.commit()
        
        try:
            # Check if cancelled before starting
            if task_id:
                from utils.task_manager import task_manager
                if task_manager.is_cancelled(task_id):
                    raise Exception("Website crawl cancelled")
            
            if crawl_entire_site:
                # Crawl entire website
                print(f"🔍 Starting full website crawl for: {url}")
                url_content_map = self.processor.crawl_website(url, max_pages=max_pages, task_id=task_id)
                
                total_chunks = 0
                pages_crawled = len(url_content_map)
                
                # Process each crawled page
                for page_url, text_content in url_content_map.items():
                    # Check if cancelled during processing
                    if task_id and task_manager.is_cancelled(task_id):
                        raise Exception("Website crawl cancelled")
                    
                    chunks = self.processor.chunk_text(text_content)
                    
                    # Prepare metadata with page URL
                    metadatas = [{
                        "source": page_url,
                        "source_type": "website",
                        "base_url": url,
                        "chunk_index": i
                    } for i in range(len(chunks))]
                    
                    # Add to vector store
                    self.vector_store.add_documents(chatbot.bot_id, chunks, metadatas)
                    total_chunks += len(chunks)
                    print(f"  ✅ Processed {page_url}: {len(chunks)} chunks")
                
                print(f"\n🎉 Successfully processed {pages_crawled} pages with {total_chunks} total chunks!")
                
                # Update website source record
                website_source.pages_crawled = pages_crawled
                website_source.chunks_count = total_chunks
                
            else:
                # Process only single URL (original behavior)
                print(f"📄 Processing single page: {url}")
                text = self.processor.process_website(url)
                chunks = self.processor.chunk_text(text)
                
                # Prepare metadata
                metadatas = [{
                    "source": url,
                    "source_type": "website",
                    "chunk_index": i
                } for i in range(len(chunks))]
                
                # Add to vector store
                self.vector_store.add_documents(chatbot.bot_id, chunks, metadatas)
                print(f"✅ Processed 1 page with {len(chunks)} chunks")
                
                # Update website source record
                website_source.pages_crawled = 1
                website_source.chunks_count = len(chunks)
            
            # Update status
            website_source.status = "completed"
            website_source.content_extracted = True
            website_source.last_crawled = datetime.utcnow()
            db.commit()
            
            return True
        except Exception as e:
            print(f"❌ Error processing website: {e}")
            website_source.status = "failed"
            db.commit()
            raise e
