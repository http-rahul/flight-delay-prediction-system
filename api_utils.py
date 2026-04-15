import requests

API_KEY = "1f4c439aa1f1522e8b27bb66f67b06e5"

def get_flight_data(flight_number):
    url = f"http://api.aviationstack.com/v1/flights?access_key={API_KEY}&flight_iata={flight_number}"
    
    response = requests.get(url)
    data = response.json()
    
    if 'data' not in data or len(data['data']) == 0:
        return None
    
    flight = data['data'][0]

    try:
        airline = flight['airline']['iata']
        origin = flight['departure']['iata']
        dest = flight['arrival']['iata']
        time = flight['departure']['scheduled']
    except:
        return None

    return airline, origin, dest, time