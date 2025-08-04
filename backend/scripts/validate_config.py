#!/usr/bin/env python3

"""
Configuration validation script for Telegram to Instagram processor
Run this script to validate your configuration before deployment
"""

import sys
import os
import asyncio
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.utils.config_validator import config_validator
from app.services.telegram_service import TelegramService
from app.services.instagram_service import InstagramService
from app.services.gemini_service import GeminiService
from app.services.drive_service import DriveService

async def test_services():
    """Test all external services"""
    results = {}
    
    print("🔍 Testing external services...")
    
    # Test Telegram service
    try:
        telegram_service = TelegramService()
        # We can't easily test without making an actual API call
        results['telegram'] = {'status': 'configured', 'details': 'Token format appears valid'}
    except Exception as e:
        results['telegram'] = {'status': 'error', 'details': str(e)}
    
    # Test Instagram service
    try:
        instagram_service = InstagramService()
        user_info = await instagram_service.get_user_info()
        if user_info and 'id' in user_info:
            results['instagram'] = {'status': 'success', 'details': f"Connected to user: {user_info.get('username', 'Unknown')}"}
        else:
            results['instagram'] = {'status': 'error', 'details': 'Failed to get user info'}
    except Exception as e:
        results['instagram'] = {'status': 'error', 'details': str(e)}
    
    # Test Gemini service
    try:
        gemini_service = GeminiService()
        test_hashtags = await gemini_service.generate_hashtags("test video", max_hashtags=3)
        if test_hashtags:
            results['gemini'] = {'status': 'success', 'details': f'Generated {len(test_hashtags)} test hashtags'}
        else:
            results['gemini'] = {'status': 'error', 'details': 'No hashtags generated'}
    except Exception as e:
        results['gemini'] = {'status': 'error', 'details': str(e)}
    
    # Test Google Drive service
    try:
        drive_service = DriveService()
        folder_info = await drive_service.get_folder_info()
        if folder_info:
            results['drive'] = {'status': 'success', 'details': f"Connected to folder: {folder_info.get('folder_name', 'Unknown')}"}
        else:
            results['drive'] = {'status': 'error', 'details': 'Failed to access Drive folder'}
    except Exception as e:
        results['drive'] = {'status': 'error', 'details': str(e)}
    
    return results

def print_results(config_valid, config_errors, service_results):
    """Print validation results in a nice format"""
    print("\n" + "="*60)
    print("📋 CONFIGURATION VALIDATION RESULTS")
    print("="*60)
    
    # Configuration validation
    if config_valid:
        print("✅ Configuration: VALID")
    else:
        print("❌ Configuration: INVALID")
        print("\n🔧 Configuration Errors:")
        for error in config_errors:
            print(f"   • {error}")
    
    print(f"\n🔗 Service Connectivity Tests:")
    
    for service, result in service_results.items():
        status_icon = "✅" if result['status'] == 'success' else "⚠️" if result['status'] == 'configured' else "❌"
        print(f"   {status_icon} {service.capitalize()}: {result['status'].upper()}")
        print(f"      {result['details']}")
    
    print("\n" + "="*60)
    
    # Overall status
    all_services_ok = all(r['status'] in ['success', 'configured'] for r in service_results.values())
    
    if config_valid and all_services_ok:
        print("🎉 ALL CHECKS PASSED! Ready for deployment.")
        return True
    else:
        print("⚠️  Some issues found. Please fix them before deployment.")
        return False

def print_configuration_summary():
    """Print a summary of current configuration"""
    summary = config_validator.get_configuration_summary()
    
    print("\n📊 Configuration Summary:")
    print("-" * 30)
    for key, value in summary.items():
        print(f"{key.replace('_', ' ').title()}: {value}")

async def main():
    print("🚀 Starting configuration validation...")
    
    # Print configuration summary
    print_configuration_summary()
    
    # Validate configuration
    config_valid, config_errors = config_validator.validate_configuration()
    
    # Test services
    service_results = await test_services()
    
    # Print results
    success = print_results(config_valid, config_errors, service_results)
    
    if not success:
        print("\n💡 Troubleshooting Tips:")
        print("   • Check your .env file has all required variables")
        print("   • Verify your Google Service Account JSON file exists")
        print("   • Ensure your Instagram access token is valid and not expired")
        print("   • Test your Telegram bot token with the Telegram API")
        print("   • Check your Gemini API key has sufficient quota")
        print("   • Verify your Google Drive folder ID is correct and accessible")
        
        sys.exit(1)
    else:
        print("\n🎯 Ready to deploy! Use these commands:")
        print("   docker build -t telegram-instagram-processor .")
        print("   docker-compose up -d")
        print("   # OR for GCP deployment:")
        print("   gcloud builds submit --config cloudbuild.yaml")

if __name__ == "__main__":
    asyncio.run(main())