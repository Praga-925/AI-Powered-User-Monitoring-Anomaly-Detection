# Location Configuration
# Set to True to use real-time live location detection
USE_LIVE_LOCATION = True

# Manual location is only used as fallback if live location fails
MANUAL_LOCATION_ENABLED = False
MANUAL_LOCATION = {
    "city": "Trichy",
    "region": "Tamil Nadu", 
    "country": "India",
    "latitude": 10.7905,
    "longitude": 78.7047,
    "timezone": "Asia/Kolkata",
    "notes": "Fallback location"
}

# Set to False to disable manual fallback
USE_MANUAL_LOCATION = False
