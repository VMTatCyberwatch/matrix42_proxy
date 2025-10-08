from flask import Flask, request, jsonify
from flask_basicauth import BasicAuth
import json
import requests

app = Flask(__name__)

with open('/run/secrets/matrix42_crendentials') as json_file:
    secrets = json.load(json_file)

with open('config.json') as json_file:
    config = json.load(json_file)

app.config['BASIC_AUTH_USERNAME'] = secrets.get('basic_auth_username')
app.config['BASIC_AUTH_PASSWORD'] = secrets.get('basic_auth_password')

basic_auth = BasicAuth(app)

BASE_URL = config.get('base_url')
CREATE_TICKET_ENDPOINT = config.get('create_ticket_endpoint')
RESPONSE_HEADER_FIELD = config.get('response_header_field')

API_TOKEN = secrets.get('api_token')

@app.route('/create_ticket', methods=['POST'])
@basic_auth.required
def create_ticket():
    """Créer un ticket dans Matrix42."""
    data = request.get_json()

    # Étape 1 : Obtenir l'Access Token
    headers = {
        'Authorization': f'Bearer {API_TOKEN}',
        'Content-Type': 'application/json'
    }

    try:
        response = requests.post(
            f'{BASE_URL}/M42Services/api/ApiToken/GenerateAccessTokenFromApiToken/',
            headers=headers
        )
        response.raise_for_status()
    except Exception as e:
        return jsonify(success=False, error="Error while requesting the token : "+str(e)), 500

    try:
        access_token = response.json().get(RESPONSE_HEADER_FIELD)
        if not access_token:
            return jsonify(success=False, message="Token d'accès non obtenu."), 401
        
    except Exception as e:    
        return jsonify(success=False, error="Error while decoding the token : "+str(e)), 500

    try:
        # Étape 2 : Créer le ticket
        headers_with_token = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }

        create_response = requests.post(
            f'{BASE_URL}{CREATE_TICKET_ENDPOINT}',
            headers=headers_with_token,
            json=data
        )
    except Exception as e:    
        return jsonify(success=False, error="Error while sending the ticket : "+str(e)), 500

    success = create_response.ok
    return jsonify(success=success, response_text=create_response.text), create_response.status_code

if __name__ == '__main__':
    app.run(debug=True)
