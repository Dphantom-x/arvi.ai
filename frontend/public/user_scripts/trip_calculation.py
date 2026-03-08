import googlemaps
import os

def calculate_driving_time(origin, destination):
    """
    Calculates the driving time between two locations using Google Maps.

    Args:
        origin (str): The starting point (e.g., "New York, NY").
        destination (str): The ending point (e.g., "Vancouver, BC").

    Returns:
        str: A human-readable string of the driving time, or an error message.
    """
    try:
        gmaps = googlemaps.Client(key=os.environ['Maps_API_KEY'])

        # Request directions
        directions_result = gmaps.directions(origin,
                                             destination,
                                             mode="driving",
                                             units="imperial")

        if directions_result:
            # The API returns a list of routes, usually the first one is the best.
            # A route contains a list of legs (segments of the journey).
            # For a simple A to B, there's usually one leg.
            total_duration_seconds = 0
            for route in directions_result:
                for leg in route['legs']:
                    total_duration_seconds += leg['duration']['value']

            # Convert seconds to a more readable format
            hours = total_duration_seconds // 3600
            minutes = (total_duration_seconds % 3600) // 60
            
            return f"Driving time from {origin} to {destination}: {hours} hours and {minutes} minutes."
        else:
            return f"Could not find directions for {origin} to {destination}. Check locations or API key."

    except KeyError:
        return "Error: Google Maps API key not found in environment variable 'Maps_API_KEY'."
    except googlemaps.exceptions.ApiError as e:
        return f"Google Maps API Error: {e}"
    except Exception as e:
        return f"An unexpected error occurred: {e}"

if __name__ == "__main__":
    origin_location = "New York, NY"
    destination_location = "Vancouver, BC"
    
    time_result = calculate_driving_time(origin_location, destination_location)
    print(time_result)