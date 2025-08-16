#!/usr/bin/env python3
"""
FastAPI Integration Validation Script
Validates that all email and calendar functionality has been successfully integrated.
"""

import sys
import json
from pathlib import Path

def validate_imports():
    """Validate that all required modules can be imported"""
    print("🔍 Validating imports...")
    
    try:
        from app.main import app
        print("✅ FastAPI app imported successfully")
        
        from api.routers.email_router import router as email_router
        print("✅ Email router imported successfully")
        
        from api.routers.calendar_router import router as calendar_router
        print("✅ Calendar router imported successfully")
        
        from api.routers.ai_router import router as ai_router
        print("✅ AI router imported successfully")
        
        from api.routers.analytics_router import router as analytics_router
        print("✅ Analytics router imported successfully")
        
        from api.routers.health_router import router as health_router
        print("✅ Health router imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def validate_services():
    """Validate that all services can be imported"""
    print("\n🔍 Validating services...")
    
    try:
        from services.enhanced_email_processor import EnhancedEmailProcessor
        print("✅ Enhanced email processor imported")
        
        from services.calendar_service import GoogleCalendarManager
        print("✅ Google Calendar manager imported")
        
        from services.scheduler_service import SmartScheduler
        print("✅ Smart scheduler imported")
        
        from services.ai_service import AICalendarAssistant
        print("✅ AI calendar assistant imported")
        
        from services.learning_service import LearningEngine
        print("✅ Learning engine imported")
        
        return True
        
    except ImportError as e:
        print(f"❌ Service import error: {e}")
        return False

def validate_models():
    """Validate that all models can be imported"""
    print("\n🔍 Validating models...")
    
    try:
        from models.email_models import EnhancedEmail, UserPreferences
        print("✅ Email models imported")
        
        from models.calendar_models import CalendarEvent
        print("✅ Calendar models imported")
        
        return True
        
    except ImportError as e:
        print(f"❌ Model import error: {e}")
        return False

def validate_schemas():
    """Validate that all Pydantic schemas can be imported"""
    print("\n🔍 Validating schemas...")
    
    try:
        from api.schemas.email_schemas import EmailProcessRequest, EmailProcessResponse
        print("✅ Email schemas imported")
        
        from api.schemas.calendar_schemas import CalendarEventRequest, CalendarEventResponse
        print("✅ Calendar schemas imported")
        
        return True
        
    except ImportError as e:
        print(f"❌ Schema import error: {e}")
        return False

def validate_dependencies():
    """Validate that all dependencies can be imported"""
    print("\n🔍 Validating dependencies...")
    
    try:
        from api.deps.services import get_email_processor, get_calendar_manager
        print("✅ Service dependencies imported")
        
        from api.deps.database import get_db_manager
        print("✅ Database dependencies imported")
        
        return True
        
    except ImportError as e:
        print(f"❌ Dependency import error: {e}")
        return False

def validate_routes():
    """Validate that all routes are properly registered"""
    print("\n🔍 Validating routes...")
    
    try:
        from app.main import app
        
        # Get all routes
        routes = []
        for route in app.routes:
            if hasattr(route, 'path') and hasattr(route, 'methods'):
                routes.append({
                    'path': route.path,
                    'methods': list(route.methods)
                })
        
        # Count routes by category
        email_routes = [r for r in routes if '/api/v1/emails/' in r['path']]
        calendar_routes = [r for r in routes if '/api/v1/calendar/' in r['path']]
        ai_routes = [r for r in routes if '/api/v1/ai/' in r['path']]
        analytics_routes = [r for r in routes if '/api/v1/analytics/' in r['path']]
        health_routes = [r for r in routes if '/api/v1/health/' in r['path']]
        
        print(f"✅ Total routes: {len(routes)}")
        print(f"✅ Email routes: {len(email_routes)}")
        print(f"✅ Calendar routes: {len(calendar_routes)}")
        print(f"✅ AI routes: {len(ai_routes)}")
        print(f"✅ Analytics routes: {len(analytics_routes)}")
        print(f"✅ Health routes: {len(health_routes)}")
        
        # Verify key endpoints exist
        key_endpoints = [
            '/api/v1/emails/process',
            '/api/v1/emails/fetch',
            '/api/v1/calendar/events',
            '/api/v1/calendar/calendars',
            '/api/v1/ai/classify-email',
            '/api/v1/ai/schedule',
            '/api/v1/analytics/email-stats',
            '/api/v1/health/status'
        ]
        
        missing_endpoints = []
        for endpoint in key_endpoints:
            if not any(endpoint in route['path'] for route in routes):
                missing_endpoints.append(endpoint)
        
        if missing_endpoints:
            print(f"❌ Missing endpoints: {missing_endpoints}")
            return False
        else:
            print("✅ All key endpoints are registered")
            return True
            
    except Exception as e:
        print(f"❌ Route validation error: {e}")
        return False

def validate_app_config():
    """Validate FastAPI app configuration"""
    print("\n🔍 Validating app configuration...")
    
    try:
        from app.main import app
        
        # Check app metadata
        if app.title != "Email & Calendar AI Processing Backend":
            print(f"❌ Unexpected app title: {app.title}")
            return False
        
        if app.version != "1.0.0":
            print(f"❌ Unexpected app version: {app.version}")
            return False
        
        # Check if docs are enabled
        if not app.docs_url:
            print("❌ API documentation is disabled")
            return False
        
        print("✅ App configuration is correct")
        print(f"✅ App title: {app.title}")
        print(f"✅ App version: {app.version}")
        print(f"✅ Docs URL: {app.docs_url}")
        
        return True
        
    except Exception as e:
        print(f"❌ App configuration error: {e}")
        return False

def validate_file_structure():
    """Validate that all required files exist"""
    print("\n🔍 Validating file structure...")
    
    required_files = [
        'app/main.py',
        'api/routers/email_router.py',
        'api/routers/calendar_router.py',
        'api/routers/ai_router.py',
        'api/routers/analytics_router.py',
        'api/routers/health_router.py',
        'api/schemas/email_schemas.py',
        'api/schemas/calendar_schemas.py',
        'api/deps/services.py',
        'api/deps/database.py',
        'services/enhanced_email_processor.py',
        'services/calendar_service.py',
        'services/scheduler_service.py',
        'services/ai_service.py',
        'services/learning_service.py',
        'models/email_models.py',
        'models/calendar_models.py',
        'database/db_manager.py',
        'utils/logger.py',
        'config.py',
        'requirements.txt',
        'start_server.py',
        'README_FASTAPI.md'
    ]
    
    missing_files = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    else:
        print(f"✅ All {len(required_files)} required files exist")
        return True

def main():
    """Main validation function"""
    print("🚀 FastAPI Integration Validation")
    print("=" * 50)
    
    validations = [
        ("File Structure", validate_file_structure),
        ("Imports", validate_imports),
        ("Services", validate_services),
        ("Models", validate_models),
        ("Schemas", validate_schemas),
        ("Dependencies", validate_dependencies),
        ("Routes", validate_routes),
        ("App Configuration", validate_app_config)
    ]
    
    results = []
    for name, validation_func in validations:
        try:
            result = validation_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ {name} validation failed with exception: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 VALIDATION SUMMARY")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{name:20} {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} validations passed")
    
    if passed == total:
        print("\n🎉 ALL VALIDATIONS PASSED!")
        print("✅ FastAPI integration is complete and ready to use!")
        print("\n🚀 Next steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Configure environment variables in .env file")
        print("3. Start server: python start_server.py")
        print("4. Access API docs: http://localhost:8000/docs")
        return 0
    else:
        print(f"\n⚠️  {total - passed} validation(s) failed")
        print("Please fix the issues above before proceeding")
        return 1

if __name__ == "__main__":
    sys.exit(main())



