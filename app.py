from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import requests
from datetime import datetime
import os
import re

app = Flask(__name__)
CORS(app)

# ============================================
# Backendless Configuration - Already Configured
# ============================================

# Backendless Credentials (Your credentials are already here)
APPLICATION_ID = "8D85DE44-2C1B-4C11-B9EF-066406242F05"
REST_API_KEY = "5B3A3A7E-B559-4AD6-B624-E2BEC727A6B5"

# Backendless URLs
BACKENDLESS_URL = f"https://api.backendless.com/{APPLICATION_ID}/{REST_API_KEY}/data/Contacts"

@app.route('/')
def home():
    """Serve the main portfolio page"""
    return render_template('index.html')

@app.route('/api/contact', methods=['POST'])
def save_contact():
    """Save contact form data to Backendless"""
    try:
        data = request.json
        
        # Validate required fields
        if not data.get('name') or not data.get('email') or not data.get('message'):
            return jsonify({
                "success": False,
                "message": "All fields are required"
            }), 400
        
        # Validate email format
        email = data.get('email')
        if not is_valid_email(email):
            return jsonify({
                "success": False,
                "message": "Please enter a valid email address"
            }), 400
        
        # Prepare data for Backendless
        contact_data = {
            "name": data.get('name'),
            "email": email,
            "message": data.get('message'),
            "timestamp": datetime.now().isoformat()
        }
        
        # Send to Backendless
        headers = {
            "Content-Type": "application/json"
        }
        
        response = requests.post(
            BACKENDLESS_URL, 
            json=contact_data, 
            headers=headers
        )
        
        if response.status_code in [200, 201]:
            return jsonify({
                "success": True,
                "message": "✅ Message sent successfully! I'll get back to you soon."
            }), 200
        else:
            # Log error for debugging
            print(f"Backendless Error: {response.status_code} - {response.text}")
            return jsonify({
                "success": False,
                "message": "❌ Failed to save message. Please try again later."
            }), 500
            
    except requests.exceptions.RequestException as e:
        print(f"Network Error: {str(e)}")
        return jsonify({
            "success": False,
            "message": "❌ Network error. Please check your connection."
        }), 500
    except Exception as e:
        print(f"Unexpected Error: {str(e)}")
        return jsonify({
            "success": False,
            "message": f"❌ Server error: {str(e)}"
        }), 500

@app.route('/api/messages', methods=['GET'])
def get_messages():
    """Retrieve all messages from Backendless (protected - add authentication in production)"""
    try:
        headers = {
            "Content-Type": "application/json"
        }
        
        response = requests.get(BACKENDLESS_URL, headers=headers)
        
        if response.status_code == 200:
            messages = response.json()
            return jsonify({
                "success": True,
                "messages": messages
            }), 200
        else:
            return jsonify({
                "success": False,
                "message": "Failed to retrieve messages"
            }), 500
            
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

def is_valid_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)