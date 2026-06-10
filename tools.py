import requests


def get_weather(city: str, api_key: str) -> str:
    """Fetch current weather for a city using OpenWeatherMap API."""
    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": city,
            "appid": api_key,
            "units": "metric"
        }
        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        if response.status_code == 200:
            weather = data["weather"][0]["description"]
            temp = data["main"]["temp"]
            feels_like = data["main"]["feels_like"]
            humidity = data["main"]["humidity"]
            wind_speed = data["wind"]["speed"]
            city_name = data["name"]
            country = data["sys"]["country"]

            return (
                f"City: {city_name}, {country}\n"
                f"Condition: {weather.capitalize()}\n"
                f"Temperature: {temp}°C (Feels like {feels_like}°C)\n"
                f"Humidity: {humidity}%\n"
                f"Wind Speed: {wind_speed} m/s"
            )
        else:
            return f"Could not fetch weather for '{city}'. Error: {data.get('message', 'Unknown error')}"
    except Exception as e:
        return f"Weather API error: {str(e)}"


def get_stock_price(symbol: str, api_key: str) -> str:
    """Fetch current stock price using Alpha Vantage API."""
    try:
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "GLOBAL_QUOTE",
            "symbol": symbol,
            "apikey": api_key
        }
        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        quote = data.get("Global Quote", {})
        if quote and quote.get("05. price"):
            price = float(quote["05. price"])
            change = float(quote["09. change"])
            change_pct = quote["10. change percent"]
            volume = int(quote["06. volume"])
            prev_close = float(quote["08. previous close"])

            direction = "📈" if change >= 0 else "📉"
            return (
                f"Symbol: {symbol}\n"
                f"Price: ${price:.2f} {direction}\n"
                f"Change: ${change:+.2f} ({change_pct})\n"
                f"Previous Close: ${prev_close:.2f}\n"
                f"Volume: {volume:,}"
            )
        else:
            return f"Could not fetch stock data for '{symbol}'. Check the symbol or try again later."
    except Exception as e:
        return f"Stock API error: {str(e)}"
