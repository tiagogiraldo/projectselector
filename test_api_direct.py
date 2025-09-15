#!/usr/bin/env python3
"""
Test script to directly test the API endpoint.
"""

import requests
import json

def test_api_direct():
    """Test the API endpoint directly."""
    
    # Your photocopier project
    description = '''Lethbridge Community College is considering purchasing new industrial photocopier equipment and has narrowed the choices down to two comparable Xerox and Canon machines. The Xerox machine can be acquired for $81,900 today and is expected to have a life of four years with savings of $31,000 in labour and materials each year. A $10,000 maintenance package is expected to be purchased at the beginning of year three, and the machine can be sold for $16,000 after the four years. The Canon machine retails for $74,800 and is forecasted to save $26,000 in labour and materials each year. A $4,000 maintenance procedure is needed at the beginning of both years three and four. The salvage value of the machine is estimated at $11,750. The cost of capital is 11%. Which machine should be purchased, and how much money will it save over the alternative?'''
    
    rate = 11.0  # 11% as entered in Gradio
    
    print('🔍 Testing API Endpoint Directly')
    print('=' * 40)
    
    try:
        # Test if the server is responding
        response = requests.get('http://127.0.0.1:7860')
        print(f'✅ Server is responding: {response.status_code}')
        
        # Try to get the API info
        api_response = requests.get('http://127.0.0.1:7860/api/')
        if api_response.status_code == 200:
            print('✅ API endpoint is accessible')
        else:
            print(f'❌ API endpoint returned: {api_response.status_code}')
            
    except Exception as e:
        print(f'❌ Error testing API: {e}')

if __name__ == "__main__":
    test_api_direct()