from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from typing import List
import uuid
from database import get_db
from schemas import DocumentResponse, WebsiteSourceCreate, WebsiteSourceResponse
from services.document_service import DocumentService
from services.chatbot_service import ChatbotService
from models import WebsiteSource, Chatbot
from utils.task_manager import task_manager

router = APIRouter(tags=["Documents"])
document_service = DocumentService()

@router.post("/cancel-task/{task_id}", status_code=status.HTTP_200_OK)
def cancel_task(task_id: str):
    """Cancel a running task"""
    success = task_manager.cancel_task(task_id)
    if success:
        return {"message": "Task cancelled successfully"}
    else:
        raise HTTPException(status_code=404, detail="Task not found or already completed")

@router.get("/tasks/active", response_model=List[dict])
def get_active_tasks():
    """Get all active tasks"""
    active_tasks = []
    for task_id, task_info in task_manager.tasks.items():
        if task_info['status'] == 'running':
            active_tasks.append({
                "task_id": task_id,
                "type": task_info['type'],
                "status": task_info['status'],
                "created_at": task_info['created_at']
            })
    return active_tasks


@router.post("/{chatbot_id}/upload/", response_model=dict, status_code=status.HTTP_202_ACCEPTED)
async def upload_document(
    chatbot_id: str,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """Upload multiple documents to a chatbot's knowledge base"""
    
    # Get chatbot by bot_id (UUID)
    chatbot = db.query(Chatbot).filter(Chatbot.bot_id == chatbot_id).first()
    if not chatbot and chatbot_id.isdigit():
        chatbot = ChatbotService.get_chatbot(db, int(chatbot_id))
    
    if not chatbot:
        raise HTTPException(status_code=404, detail="Chatbot not found")
    
    # Create task for tracking
    task_id = str(uuid.uuid4())
    task_manager.create_task(task_id, 'upload')
    
    # Start background processing
    import asyncio
    asyncio.create_task(process_upload_background(db, chatbot.id, files, task_id))
    
    return {"task_id": task_id, "message": "Upload started", "status": "processing"}

async def process_upload_background(db, chatbot_id, files, task_id):
    """Background task for file upload processing"""
    try:
        for file in files:
            if task_manager.is_cancelled(task_id):
                break
            await document_service.upload_document(db, chatbot_id, file, task_id)
        
        if not task_manager.is_cancelled(task_id):
            task_manager.complete_task(task_id)
    except Exception as e:
        print(f"Background upload error: {e}")
    finally:
        task_manager.remove_task(task_id)


@router.get("/{chatbot_id}/documents/", response_model=dict)
def list_documents(
    chatbot_id: str,
    db: Session = Depends(get_db)
):
    """List all documents for a chatbot with active tasks"""
    chatbot = db.query(Chatbot).filter(Chatbot.bot_id == chatbot_id).first()
    if not chatbot and chatbot_id.isdigit():
        chatbot = ChatbotService.get_chatbot(db, int(chatbot_id))
    
    if not chatbot:
        raise HTTPException(status_code=404, detail="Chatbot not found")
    
    # Get uploaded documents
    documents = document_service.get_documents(db, chatbot.id)
    
    # Also get website sources and convert them to document format for display
    websites = db.query(WebsiteSource).filter(WebsiteSource.chatbot_id == chatbot.id).all()
    
    # Convert websites to DocumentResponse format
    website_docs = []
    for ws in websites:
        website_docs.append({
            "id": ws.id,
            "chatbot_id": ws.chatbot_id,
            "filename": f"Website: {ws.url}",
            "file_path": ws.url,
            "file_type": "website",
            "file_size": 0,  # Websites don't have file size
            "status": ws.status,
            "chunks_count": ws.chunks_count or 0,
            "uploaded_at": ws.created_at,
            "processed_at": ws.last_crawled,
            "error_message": None
        })
    
    # Get active tasks
    active_tasks = []
    for task_id, task_info in task_manager.tasks.items():
        if task_info['status'] == 'running':
            active_tasks.append({
                "task_id": task_id,
                "type": task_info['type'],
                "status": task_info['status'],
                "created_at": task_info['created_at']
            })
    
    # Combine both lists
    all_documents = list(documents) + website_docs
    return {"documents": all_documents, "active_tasks": active_tasks}


@router.delete("/documents/{document_id}/", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """Delete a document or website source"""
    from models import Document
    
    # Try to delete as regular document first
    document = db.query(Document).filter(Document.id == document_id).first()
    if document:
        db.delete(document)
        db.commit()
        return None
    
    # Try to delete as website source
    website_source = db.query(WebsiteSource).filter(WebsiteSource.id == document_id).first()
    if website_source:
        db.delete(website_source)
        db.commit()
        return None
    
    raise HTTPException(status_code=404, detail="Document not found")


@router.post("/{chatbot_id}/crawl-website/", response_model=dict, status_code=status.HTTP_202_ACCEPTED)
async def add_website_source(
    chatbot_id: str,
    website_data: WebsiteSourceCreate,
    db: Session = Depends(get_db)
):
    """Add a website URL as a data source"""
    chatbot = db.query(Chatbot).filter(Chatbot.bot_id == chatbot_id).first()
    if not chatbot and chatbot_id.isdigit():
        chatbot = ChatbotService.get_chatbot(db, int(chatbot_id))
    
    if not chatbot:
        raise HTTPException(status_code=404, detail="Chatbot not found")
    
    # Create task for tracking
    task_id = str(uuid.uuid4())
    task_manager.create_task(task_id, 'crawl')
    
    # Start background processing
    import asyncio
    asyncio.create_task(process_website_background(
        db, chatbot.id, website_data.url, 
        website_data.crawl_entire_site, website_data.max_pages, task_id
    ))
    
    return {"task_id": task_id, "message": "Website crawl started", "status": "processing"}

async def process_website_background(db, chatbot_id, url, crawl_entire_site, max_pages, task_id):
    """Background task for website processing"""
    try:
        await document_service.process_website(
            db, chatbot_id, url, crawl_entire_site, max_pages, task_id
        )
        if not task_manager.is_cancelled(task_id):
            task_manager.complete_task(task_id)
    except Exception as e:
        print(f"Background crawl error: {e}")
    finally:
        task_manager.remove_task(task_id)


@router.get("/{chatbot_id}/websites", response_model=List[WebsiteSourceResponse])
def list_website_sources(
    chatbot_id: int,
    db: Session = Depends(get_db)
):
    """List all website sources for a chatbot"""
    chatbot = ChatbotService.get_chatbot(db, chatbot_id)
    if not chatbot:
        raise HTTPException(status_code=404, detail="Chatbot not found")
    
    websites = db.query(WebsiteSource).filter(WebsiteSource.chatbot_id == chatbot_id).all()
    return websites
