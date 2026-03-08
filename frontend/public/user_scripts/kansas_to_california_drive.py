import googlemaps
import os

# Initialize the Google Maps client with your API key
gmaps = googlemaps.Client(key=os.environ['Maps_API_KEY'])

# Define origin and destination
origin = "Lawrence, Kansas"
destination = "Palo Alto, California"

try:
    # Request directions
    # 'driving' is the default mode, but good to be explicit
    directions_result = gmaps.directions(origin,
                                         destination,
                                         mode="driving")

    # The directions_result is a list of routes.
    # We'll take the first route and its first leg to get the duration.
    if directions_result:
        # Each route has a list of 'legs' (segments of the journey)
        # For a simple A to B, there's usually one leg.
        first_route = directions_result[0]
        first_leg = first_route['legs'][0]

        # The 'duration' object contains both 'value' (in seconds) and 'text' (human-readable string)
        duration_text = first_leg['duration']['text']
        duration_seconds = first_leg['duration']['value']

        print(f"Driving time from {origin} to {destination}: {duration_text}")
        # print(f"(Approximately {duration_seconds} seconds)") # Optional: print in seconds
    else:
        print(f"Could not find driving directions from {origin} to {destination}.")

except Exception as e:
    print(f"An error occurred: {e}")
    print("Please ensure your 'Maps_API_KEY' environment variable is set correctly and the API key has access to the Directions API.")