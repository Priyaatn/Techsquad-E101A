from flask import Flask, render_template, request, jsonify
from NO_LLM import AdvancedWebNavAssistant
import os

app = Flask(__name__)

# Initialize the assistant globally so it persists between requests
assistant = AdvancedWebNavAssistant()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/load-url', methods=['POST'])
def load_url():
    data = request.json
    url = data.get('url')
    if not url:
        return jsonify({'success': False, 'message': 'No URL provided'})
    
    # Use the existing logic from NO_LLM.py
    success = assistant.load_site(url)
    if success:
        return jsonify({'success': True, 'message': 'Website loaded successfully!'})
    else:
        return jsonify({'success': False, 'message': 'Failed to load website.'})

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message')
    if not message:
        return jsonify({'response': 'Please enter a message.'})
    
    response = assistant.get_response(message)
    return jsonify({'response': response})

if __name__ == '__main__':
    app.run(debug=True)