"""
Database Migration Script
Adds pages_crawled and chunks_count columns to website_sources table
"""
import sqlite3
import os
from config import settings

def migrate_database():
    """Add new columns to website_sources table"""
    db_path = settings.DATABASE_URL.replace("sqlite:///", "")
    
    if not os.path.exists(db_path):
        print(f"❌ Database not found at: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if columns already exist
        cursor.execute("PRAGMA table_info(website_sources)")
        columns = [col[1] for col in cursor.fetchall()]
        
        changes_made = False
        
        if 'pages_crawled' not in columns:
            print("📝 Adding 'pages_crawled' column to website_sources...")
            cursor.execute("ALTER TABLE website_sources ADD COLUMN pages_crawled INTEGER DEFAULT 0")
            changes_made = True
            print("✅ Added 'pages_crawled' column")
        else:
            print("ℹ️  'pages_crawled' column already exists")
        
        if 'chunks_count' not in columns:
            print("📝 Adding 'chunks_count' column to website_sources...")
            cursor.execute("ALTER TABLE website_sources ADD COLUMN chunks_count INTEGER DEFAULT 0")
            changes_made = True
            print("✅ Added 'chunks_count' column")
        else:
            print("ℹ️  'chunks_count' column already exists")
        
        if changes_made:
            conn.commit()
            print("\n🎉 Database migration completed successfully!")
        else:
            print("\n✅ Database is already up to date!")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("DATABASE MIGRATION SCRIPT")
    print("=" * 60)
    print()
    
    success = migrate_database()
    
    print()
    print("=" * 60)
    if success:
        print("✅ Migration process completed")
    else:
        print("❌ Migration process failed")
    print("=" * 60)
