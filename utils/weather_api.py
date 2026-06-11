"""Weather API integration for farming recommendations."""
import requests
from config import Config
from utils.logger import logger


def get_weather(city='London', lat=None, lon=None):
    """
    Fetch weather data from OpenWeatherMap API.
    Returns weather dict or None if API key not configured.
    """
    if not Config.WEATHER_API_KEY:
        return get_mock_weather(city)

    try:
        params = {
            'appid': Config.WEATHER_API_KEY,
            'units': 'metric'
        }
        if lat and lon:
            params['lat'] = lat
            params['lon'] = lon
        else:
            params['q'] = city

        response = requests.get(Config.WEATHER_API_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        return {
            'city': data.get('name', city),
            'temperature': data['main']['temp'],
            'humidity': data['main']['humidity'],
            'description': data['weather'][0]['description'],
            'wind_speed': data['wind']['speed'],
            'icon': data['weather'][0]['icon']
        }
    except Exception as e:
        logger.warning(f'Weather API error: {e}')
        return get_mock_weather(city)


def get_mock_weather(city='London'):
    """Return mock weather data when API is unavailable."""
    return {
        'city': city,
        'temperature': 24.5,
        'humidity': 65,
        'description': 'partly cloudy',
        'wind_speed': 3.2,
        'icon': '02d',
        'mock': True
    }


def get_weather_recommendations(weather, crop_type=None):
    """Generate farming recommendations based on weather."""
    recommendations = []
    temp = weather.get('temperature', 20)
    humidity = weather.get('humidity', 50)

    if humidity > 80:
        recommendations.append({
            'type': 'alert',
            'message': 'High humidity detected. Risk of fungal diseases increased. Ensure proper ventilation.'
        })
    elif humidity < 30:
        recommendations.append({
            'type': 'warning',
            'message': 'Low humidity. Increase irrigation frequency for optimal crop health.'
        })

    if temp > 35:
        recommendations.append({
            'type': 'alert',
            'message': 'High temperature alert. Provide shade and increase watering to prevent heat stress.'
        })
    elif temp < 10:
        recommendations.append({
            'type': 'warning',
            'message': 'Low temperature. Protect sensitive crops from frost damage.'
        })

    if 20 <= temp <= 30 and 50 <= humidity <= 70:
        recommendations.append({
            'type': 'success',
            'message': 'Weather conditions are favorable for most crop activities.'
        })

    if crop_type:
        recommendations.append({
            'type': 'info',
            'message': f'Current conditions are suitable for monitoring {crop_type} for early disease signs.'
        })

    return recommendations
