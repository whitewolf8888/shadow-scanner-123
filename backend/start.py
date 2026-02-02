import sys
import os

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Now import everything explicitly
print("Loading application...")

try:
    # Test imports one by one
    print("1. Loading config...")
    from config import get_settings
    
    print("2. Loading security...")
    from app.core.security import FortressGuard
    
    print("3. Loading database...")
    from app.models.database import init_db
    
    print("4. Loading main app...")
    from app.main import app
    
    print("✅ All imports successful!")
    
    # Start server
    import uvicorn
    print("🚀 Starting server on http://0.0.0.0:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    input("Press Enter to exit...")