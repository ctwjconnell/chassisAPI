#!/usr/bin/env python3
"""
Migration script to move vectors from PostgreSQL to Qdrant
Keeps all metadata in PostgreSQL, only moves vectors to Qdrant for fast similarity search
"""

import asyncio
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.services.qdrant_service import qdrant_service
from src.config.database import engine
from sqlalchemy import text
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def main():
    """Main migration function"""
    print("🚀 Starting PostgreSQL to Qdrant Migration")
    print("=" * 50)
    
    try:
        # Check Qdrant connection
        print("1. Checking Qdrant connection...")
        collection_info = await qdrant_service.get_collection_info()
        print(f"   ✅ Connected to Qdrant")
        print(f"   📊 Collection: {qdrant_service.collection_name}")
        print(f"   📈 Current vectors: {collection_info.get('points_count', 0):,}")
        
        # Check PostgreSQL connection
        print("\n2. Checking PostgreSQL connection...")
        with engine.connect() as conn:
            result = conn.execute(text("SELECT COUNT(*) FROM chunked_embeddings"))
            total_embeddings = result.fetchone()[0]
            print(f"   ✅ Connected to PostgreSQL")
            print(f"   📊 Total embeddings: {total_embeddings:,}")
        
        if total_embeddings == 0:
            print("   ⚠️  No embeddings found in PostgreSQL")
            return
        
        # Ask for confirmation
        print(f"\n3. Migration Plan:")
        print(f"   📦 Batch size: 1,000 vectors per batch")
        print(f"   🎯 Target: {total_embeddings:,} vectors")
        print(f"   📍 Destination: Qdrant collection '{qdrant_service.collection_name}'")
        print(f"   💾 PostgreSQL: Metadata will remain in PostgreSQL")
        
        response = input("\n❓ Proceed with migration? (y/N): ").strip().lower()
        if response != 'y':
            print("   ❌ Migration cancelled")
            return
        
        # Start migration
        print(f"\n4. Starting migration...")
        print("   🔄 This may take several minutes for large datasets...")
        
        result = await qdrant_service.migrate_from_postgresql(
            batch_size=1000,
            start_id=None
        )
        
        if result["success"]:
            print(f"\n✅ Migration completed successfully!")
            print(f"   📊 Vectors migrated: {result['total_migrated']:,}")
            print(f"   📦 Batches processed: {result['batches_processed']}")
            
            # Show final collection info
            final_info = await qdrant_service.get_collection_info()
            print(f"\n📈 Final Qdrant collection status:")
            print(f"   📊 Total points: {final_info.get('points_count', 0):,}")
            print(f"   🔍 Indexed vectors: {final_info.get('indexed_vectors_count', 0):,}")
            print(f"   📁 Segments: {final_info.get('segments_count', 0)}")
            
            print(f"\n🎉 Migration complete! You can now use Qdrant for fast vector search.")
            print(f"   💡 Update your RAG service to use Qdrant instead of PostgreSQL vectors.")
            
        else:
            print(f"\n❌ Migration failed: {result.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"\n💥 Migration failed with error: {e}")
        import traceback
        traceback.print_exc()

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...")
    
    # Check environment variables
    required_vars = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("   Please check your .env file")
        return False
    
    # Check Qdrant connection
    try:
        from qdrant_client import QdrantClient
        client = QdrantClient(host=os.getenv("QDRANT_HOST", "localhost"), port=int(os.getenv("QDRANT_PORT", "6333")))
        client.get_collections()
        print("✅ Qdrant connection successful")
    except Exception as e:
        print(f"❌ Qdrant connection failed: {e}")
        print("   Please ensure Qdrant is running on the specified host/port")
        return False
    
    # Check PostgreSQL connection
    try:
        from src.config.database import engine
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("✅ PostgreSQL connection successful")
    except Exception as e:
        print(f"❌ PostgreSQL connection failed: {e}")
        print("   Please check your database configuration")
        return False
    
    print("✅ All requirements met!")
    return True

if __name__ == "__main__":
    print("🔄 PostgreSQL to Qdrant Vector Migration")
    print("=" * 50)
    
    if not check_requirements():
        print("\n❌ Requirements check failed. Please fix the issues above.")
        sys.exit(1)
    
    print("\n" + "=" * 50)
    asyncio.run(main())
