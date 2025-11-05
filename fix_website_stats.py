"""Fix website source stats - update pages_crawled"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from database import SessionLocal
from models import WebsiteSource

db = SessionLocal()

print("=" * 70)
print("FIXING WEBSITE SOURCE STATS")
print("=" * 70)
print()

websites = db.query(WebsiteSource).filter(WebsiteSource.status == 'completed').all()

print(f"Found {len(websites)} completed website sources")
print()

for ws in websites:
    if ws.pages_crawled == 0 and ws.chunks_count > 0:
        # Estimate pages based on chunks (rough estimate: ~3-4 chunks per page)
        estimated_pages = max(1, ws.chunks_count // 4)
        ws.pages_crawled = estimated_pages
        print(f"Updated: {ws.url}")
        print(f"  Chunks: {ws.chunks_count} -> Estimated pages: {estimated_pages}")
        print()

db.commit()
db.close()

print("=" * 70)
print("DONE!")
print("=" * 70)
