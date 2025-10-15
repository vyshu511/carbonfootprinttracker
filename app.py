from flask import Flask, request, jsonify
import requests
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

USERNAME = "vyshu"  # Your GeoNames username

@app.route('/api/get-population', methods=['POST'])
def get_population():
    data = request.get_json()
    city = data.get('city')
    
    if not city:
        return jsonify({
            'success': False,
            'error': 'City or place name is required'
        }), 400

    url = f"http://api.geonames.org/searchJSON?q={city}&maxRows=1&username={USERNAME}"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        result = response.json()

        if 'geonames' in result and len(result['geonames']) > 0:
            place = result['geonames'][0]
            population = place.get('population', 'Not available')
            name = place.get('name', 'Unknown')
            lat = place.get('lat')
            lng = place.get('lng')
            return jsonify({
                'success': True,
                'name': name,
                'population': population,
                'latitude': lat,
                'longitude': lng,
                'raw_data': result
            })
        else:
            return jsonify({
                'success': True,
                'name': city,
                'population': 'Not available',
                'message': 'No population data found'
            })

    except requests.exceptions.RequestException as e:
        return jsonify({
            'success': False,
            'error': f'Request error: {str(e)}'
        }), 500

@app.route('/')
def home():
    return jsonify({
        'message': 'GeoNames Population API is running!',
        'endpoints': {
            '/api/get-population': 'POST - Get population data for any city or place'
        }
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
