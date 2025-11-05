from fastapi import FastAPI
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager
from config import settings
from database import init_db
from api import chatbot_routes, document_routes, chat_routes, auth_routes, analytics_routes, streaming_routes, widget_routes
import os
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan event handler"""
    # Startup
    init_db()
    yield
    # Shutdown (if needed in future)
    pass


# Initialize FastAPI app
app = FastAPI(
    title="CEREBULB AI Chatbot Studio API",
    description="Multi-Tenant AI Chatbot Platform with RAG - by CEREBULB India Pvt. Ltd.",
    version="2.0.0",
    lifespan=lifespan
)

# Configure CORS - Permissive for development and widget embedding
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for widget embedding
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Include routers
app.include_router(auth_routes.router, prefix="/api")
app.include_router(analytics_routes.router, prefix="/api")
app.include_router(chatbot_routes.router, prefix="/api/chatbots")
app.include_router(document_routes.router, prefix="/api/chatbots")
app.include_router(chat_routes.router, prefix="/api")
app.include_router(streaming_routes.router, prefix="/api")
app.include_router(widget_routes.router, prefix="/api/widget")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/demo-assets", StaticFiles(directory="demo-cb-bot"), name="demo-assets")


@app.get("/", response_class=HTMLResponse)
def root():
    """Serve admin dashboard"""
    try:
        with open("templates/admin.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Admin dashboard not found</h1>", status_code=404)


@app.get("/demo", response_class=HTMLResponse)
def demo_website():
    """Serve demo website with integrated chatbot"""
    try:
        with open("demo-cb-bot/index.html", "r", encoding="utf-8") as f:
            html_content = f.read()
            # Fix CSS path in the HTML
            html_content = html_content.replace('href="styles.css"', 'href="/demo-assets/styles.css"')
            return HTMLResponse(content=html_content)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Demo website not found</h1>", status_code=404)


@app.get("/test-widget", response_class=HTMLResponse)
def test_widget():
    """Serve test widget page"""
    try:
        with open("test-widget.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Test widget page not found</h1>", status_code=404)


@app.get("/api")
def api_root():
    """API root endpoint"""
    return {
        "message": "CEREBULB AI Chatbot Studio API",
        "version": "2.0.0",
        "company": "CEREBULB India Pvt. Ltd.",
        "created_by": "Shivam Jayswal",
        "docs": "/docs",
        "admin": "/"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "cors": "enabled"}


@app.options("/api/{path:path}")
async def options_handler(path: str):
    """Handle OPTIONS requests for CORS preflight"""
    return {"message": "OK"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.SERVER_HOST,
        port=settings.SERVER_PORT,
        reload=True
    )
