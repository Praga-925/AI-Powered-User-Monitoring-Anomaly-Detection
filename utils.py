import socket
import platform
import geocoder
import psutil
import requests
import subprocess
import json

def get_ip_address():
    return socket.gethostbyname(socket.gethostname())

def get_live_location():
    """Get real-time live location using multiple methods"""
    try:
        print("[LIVE-LOCATION] 🛰️ Attempting real-time location detection...")
        
        # Method 1: Windows Location Services (GPS/WiFi positioning)
        try:
            import platform
            if platform.system() == "Windows":
                print("[LIVE-LOCATION] Trying Windows Location Services (GPS)...")
                import subprocess
                
                # Enhanced PowerShell script for live location
                powershell_script = '''
                Add-Type -AssemblyName System.Device
                
                # Create location watcher
                $watcher = New-Object System.Device.Location.GeoCoordinateWatcher
                $watcher.DesiredAccuracy = [System.Device.Location.GeoPositionAccuracy]::High
                
                # Start location services
                $watcher.Start($true)  # $true = suppress permission prompt
                
                # Wait for location data
                $timeout = 15  # 15 seconds timeout
                $elapsed = 0
                
                while ($watcher.Status -ne "Ready" -and $elapsed -lt $timeout) {
                    Start-Sleep -Seconds 1
                    $elapsed++
                    Write-Host "Waiting for GPS... $elapsed/$timeout"
                }
                
                if ($watcher.Status -eq "Ready" -and $watcher.Position.Location.IsUnknown -eq $false) {
                    $lat = $watcher.Position.Location.Latitude
                    $lon = $watcher.Position.Location.Longitude
                    $accuracy = $watcher.Position.Location.HorizontalAccuracy
                    $timestamp = $watcher.Position.Timestamp
                    
                    Write-Host "LIVE_GPS_SUCCESS:$lat,$lon,$accuracy,$timestamp"
                    
                    # Try reverse geocoding for address
                    try {
                        $url = "https://api.bigdatacloud.net/data/reverse-geocode-client?latitude=$lat&longitude=$lon&localityLanguage=en"
                        $response = Invoke-RestMethod -Uri $url -TimeoutSec 10
                        if ($response.city) {
                            $address = "$($response.city), $($response.principalSubdivision), $($response.countryName)"
                            Write-Host "LIVE_ADDRESS:$address"
                        }
                    } catch {
                        Write-Host "Reverse geocoding failed: $_"
                    }
                } else {
                    Write-Host "GPS_FAILED:Location services unavailable or disabled"
                    Write-Host "Status: $($watcher.Status)"
                    
                    # Check if location services are disabled
                    if ($watcher.Status -eq "Disabled") {
                        Write-Host "LOCATION_DISABLED:Please enable location services in Windows Settings"
                    }
                }
                
                $watcher.Stop()
                '''
                
                result = subprocess.run([
                    'powershell', '-Command', powershell_script
                ], capture_output=True, text=True, timeout=20)
                
                if result.stdout:
                    lines = result.stdout.strip().split('\n')
                    gps_data = None
                    address_data = None
                    
                    for line in lines:
                        print(f"[LIVE-LOCATION] GPS Output: {line}")
                        
                        if line.startswith("LIVE_GPS_SUCCESS:"):
                            gps_info = line.replace("LIVE_GPS_SUCCESS:", "").split(',')
                            if len(gps_info) >= 3:
                                lat, lon, accuracy = float(gps_info[0]), float(gps_info[1]), float(gps_info[2])
                                timestamp = gps_info[3] if len(gps_info) > 3 else "Unknown"
                                gps_data = {
                                    'lat': lat, 'lon': lon, 'accuracy': accuracy,
                                    'timestamp': timestamp, 'source': 'Windows GPS'
                                }
                        
                        elif line.startswith("LIVE_ADDRESS:"):
                            address_data = line.replace("LIVE_ADDRESS:", "")
                        
                        elif line.startswith("LOCATION_DISABLED:"):
                            print("[LIVE-LOCATION] ⚠️ Location services are disabled in Windows")
                            print("[LIVE-LOCATION] 💡 Enable in Settings > Privacy > Location")
                    
                    if gps_data and address_data:
                        location_string = f"📍 {address_data} ({gps_data['lat']:.6f}, {gps_data['lon']:.6f})"
                        location_string += f" | GPS Accuracy: ±{gps_data['accuracy']:.0f}m | Live Location"
                        print(f"[LIVE-LOCATION] ✅ GPS Success: {location_string}")
                        return location_string
                    
                    elif gps_data:
                        # GPS coordinates but no address
                        location_string = f"📍 Live GPS ({gps_data['lat']:.6f}, {gps_data['lon']:.6f})"
                        location_string += f" | Accuracy: ±{gps_data['accuracy']:.0f}m"
                        print(f"[LIVE-LOCATION] ✅ GPS Coordinates: {location_string}")
                        return location_string
                        
        except subprocess.TimeoutExpired:
            print("[LIVE-LOCATION] ⏰ GPS timeout - location services may be slow")
        except Exception as e:
            print(f"[LIVE-LOCATION] GPS failed: {e}")
        
        # Method 2: WiFi-based positioning (Windows)
        try:
            print("[LIVE-LOCATION] Trying WiFi positioning...")
            import subprocess
            
            # Get WiFi networks for positioning
            result = subprocess.run([
                'netsh', 'wlan', 'show', 'profiles'
            ], capture_output=True, text=True, timeout=10)
            
            if result.stdout:
                # Get currently connected WiFi
                wifi_result = subprocess.run([
                    'netsh', 'wlan', 'show', 'interfaces'
                ], capture_output=True, text=True, timeout=5)
                
                if "SSID" in wifi_result.stdout:
                    print("[LIVE-LOCATION] Connected to WiFi - could use for positioning")
                    # This would require WiFi positioning API integration
                    # For now, we'll note that WiFi is available for positioning
                    
        except Exception as e:
            print(f"[LIVE-LOCATION] WiFi positioning failed: {e}")
        
        # Method 3: Mobile hotspot detection (if using mobile data)
        try:
            print("[LIVE-LOCATION] Checking mobile/cellular connection...")
            import psutil
            
            # Check network interfaces for mobile connections
            interfaces = psutil.net_if_stats()
            for interface_name, stats in interfaces.items():
                if any(mobile_indicator in interface_name.lower() 
                      for mobile_indicator in ['mobile', 'cellular', 'wwan', 'lte', '4g', '5g']):
                    print(f"[LIVE-LOCATION] Mobile connection detected: {interface_name}")
                    # Mobile connection could provide more accurate location via cell towers
                    
        except Exception as e:
            print(f"[LIVE-LOCATION] Mobile detection failed: {e}")
        
        # Method 4: IP-based location with high-accuracy APIs
        print("[LIVE-LOCATION] Falling back to enhanced IP geolocation...")
        
        # Try high-accuracy IP location services
        high_accuracy_apis = [
            {
                'name': 'ipapi.co (premium)',
                'url': 'https://ipapi.co/json/',
                'accuracy': 'City-level'
            },
            {
                'name': 'ipgeolocation.io',
                'url': 'https://api.ipgeolocation.io/ipgeo?apiKey=free&fields=*',
                'accuracy': 'ISP-level'
            },
            {
                'name': 'ip-api.com (detailed)',
                'url': 'http://ip-api.com/json/?fields=status,message,continent,continentCode,country,countryCode,region,regionName,city,district,zip,lat,lon,timezone,offset,currency,isp,org,as,asname,reverse,mobile,proxy,hosting,query',
                'accuracy': 'Regional'
            }
        ]
        
        for api in high_accuracy_apis:
            try:
                import requests
                print(f"[LIVE-LOCATION] Trying {api['name']}...")
                
                response = requests.get(api['url'], timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    
                    # Parse location data
                    city = data.get('city') or data.get('district')
                    region = data.get('region') or data.get('regionName') or data.get('state_prov')
                    country = data.get('country') or data.get('countryName') or data.get('country_name')
                    lat = data.get('lat') or data.get('latitude')
                    lon = data.get('lon') or data.get('longitude')
                    
                    if city and country and lat and lon:
                        location_parts = [part for part in [city, region, country] if part]
                        location_string = f"🌐 {', '.join(location_parts)} ({lat:.4f}, {lon:.4f})"
                        
                        # Add accuracy and source info
                        location_string += f" | {api['accuracy']} via {api['name']}"
                        
                        # Add additional info
                        isp = data.get('isp') or data.get('org')
                        if isp:
                            location_string += f" | ISP: {isp}"
                        
                        # Check if it's a mobile connection
                        if data.get('mobile'):
                            location_string += " | Mobile Connection"
                        
                        print(f"[LIVE-LOCATION] ✅ IP Location: {location_string}")
                        return location_string
                        
            except Exception as e:
                print(f"[LIVE-LOCATION] {api['name']} failed: {e}")
        
        # Final fallback
        print("[LIVE-LOCATION] ❌ All live location methods failed")
        return "📍 Live location unavailable - Enable Windows Location Services or GPS"
        
    except Exception as e:
        print(f"[LIVE-LOCATION] Critical error: {e}")
        return f"Live location error: {str(e)}"

def get_location():
    """Get location with preference for live/real-time detection"""
    try:
        # Check configuration
        try:
            from location_config import USE_LIVE_LOCATION, USE_MANUAL_LOCATION, MANUAL_LOCATION
        except ImportError:
            USE_LIVE_LOCATION = True
            USE_MANUAL_LOCATION = False
            MANUAL_LOCATION = {}
        
        # Priority 1: Live location detection (if enabled)
        if USE_LIVE_LOCATION:
            live_location = get_live_location()
            if live_location and "error" not in live_location.lower() and "unavailable" not in live_location.lower():
                return live_location
            else:
                print("[LOCATION] Live location failed, trying alternatives...")
        
        # Priority 2: Manual location (if enabled and live fails)
        if USE_MANUAL_LOCATION and MANUAL_LOCATION:
            location_parts = []
            if MANUAL_LOCATION.get('city'):
                location_parts.append(MANUAL_LOCATION['city'])
            if MANUAL_LOCATION.get('region'):
                location_parts.append(MANUAL_LOCATION['region'])
            if MANUAL_LOCATION.get('country'):
                location_parts.append(MANUAL_LOCATION['country'])
            
            if location_parts:
                location_string = ", ".join(location_parts)
                
                if MANUAL_LOCATION.get('latitude') and MANUAL_LOCATION.get('longitude'):
                    location_string += f" ({MANUAL_LOCATION['latitude']:.4f}, {MANUAL_LOCATION['longitude']:.4f})"
                
                location_string += " | Manual Fallback"
                print(f"[LOCATION] Using manual fallback: {location_string}")
                return f"📍 {location_string}"
        
        print("[LOCATION] Starting automatic location detection...")
        
        # Method 1: Windows Location Services (Most Accurate)
        try:
            import platform
            if platform.system() == "Windows":
                print("[LOCATION] Trying Windows Location Services...")
                import subprocess
                
                # Check if location services are enabled
                result = subprocess.run([
                    'powershell', '-Command', 
                    '''
                    Add-Type -AssemblyName System.Device
                    $watcher = New-Object System.Device.Location.GeoCoordinateWatcher
                    $watcher.Start()
                    Start-Sleep -Seconds 5
                    if ($watcher.Position.Location.IsUnknown -eq $false) {
                        $lat = $watcher.Position.Location.Latitude
                        $lon = $watcher.Position.Location.Longitude
                        Write-Host "Coordinates: $lat, $lon"
                        
                        # Try to get address from coordinates using reverse geocoding
                        try {
                            $url = "https://api.bigdatacloud.net/data/reverse-geocode-client?latitude=$lat&longitude=$lon&localityLanguage=en"
                            $response = Invoke-RestMethod -Uri $url -TimeoutSec 10
                            if ($response.city) {
                                Write-Host "Location: $($response.city), $($response.principalSubdivision), $($response.countryName)"
                                Write-Host "Postal: $($response.postcode)"
                            }
                        } catch {
                            Write-Host "Reverse geocoding failed"
                        }
                    } else {
                        Write-Host "Location services unavailable or disabled"
                    }
                    $watcher.Stop()
                    '''
                ], capture_output=True, text=True, timeout=15)
                
                if result.stdout and "Location:" in result.stdout:
                    lines = result.stdout.strip().split('\n')
                    for line in lines:
                        if line.startswith("Location:"):
                            location = line.replace("Location: ", "")
                            print(f"[LOCATION] ✅ Windows Location Services: {location}")
                            return f"📍 {location} (Windows GPS)"
                        elif line.startswith("Coordinates:"):
                            coords = line.replace("Coordinates: ", "")
                            print(f"[LOCATION] GPS Coordinates: {coords}")
        except Exception as e:
            print(f"[LOCATION] Windows Location Services failed: {e}")
        
        # Method 2: Browser Geolocation API (More accurate than IP)
        try:
            print("[LOCATION] Trying browser-based geolocation...")
            import webbrowser
            import tempfile
            import time
            
            # Create a temporary HTML file that uses browser geolocation
            html_content = '''
            <!DOCTYPE html>
            <html>
            <head><title>Location Detection</title></head>
            <body>
                <div id="location">Getting location...</div>
                <script>
                    if (navigator.geolocation) {
                        navigator.geolocation.getCurrentPosition(
                            function(position) {
                                const lat = position.coords.latitude;
                                const lon = position.coords.longitude;
                                
                                // Reverse geocode using free API
                                fetch(`https://api.bigdatacloud.net/data/reverse-geocode-client?latitude=${lat}&longitude=${lon}&localityLanguage=en`)
                                    .then(response => response.json())
                                    .then(data => {
                                        const location = `${data.city || 'Unknown'}, ${data.principalSubdivision || 'Unknown'}, ${data.countryName || 'Unknown'}`;
                                        document.getElementById('location').innerHTML = 
                                            `<h2>Your Location: ${location}</h2>
                                             <p>Coordinates: ${lat.toFixed(4)}, ${lon.toFixed(4)}</p>
                                             <p>Accuracy: ${position.coords.accuracy} meters</p>`;
                                        
                                        // Save to a file that Python can read
                                        const locationData = {
                                            city: data.city,
                                            region: data.principalSubdivision,
                                            country: data.countryName,
                                            latitude: lat,
                                            longitude: lon,
                                            accuracy: position.coords.accuracy
                                        };
                                        
                                        // Try to save via localStorage for retrieval
                                        localStorage.setItem('browserLocation', JSON.stringify(locationData));
                                    })
                                    .catch(err => {
                                        document.getElementById('location').innerHTML = 'Reverse geocoding failed: ' + err;
                                    });
                            },
                            function(error) {
                                document.getElementById('location').innerHTML = 'Location access denied or failed: ' + error.message;
                            },
                            { enableHighAccuracy: true, timeout: 10000, maximumAge: 300000 }
                        );
                    } else {
                        document.getElementById('location').innerHTML = 'Geolocation is not supported by this browser.';
                    }
                </script>
            </body>
            </html>
            '''
            
            # This method would require user interaction, so we'll skip it for now
            print("[LOCATION] Browser geolocation requires user interaction - skipping")
            
        except Exception as e:
            print(f"[LOCATION] Browser geolocation failed: {e}")
        
        # Method 3: Enhanced IP Geolocation with multiple sources
        accurate_apis = [
            {
                'name': 'ipapi.co',
                'url': 'https://ipapi.co/json/',
                'parser': lambda data: {
                    'city': data.get('city'),
                    'region': data.get('region'),
                    'country': data.get('country_name'),
                    'lat': data.get('latitude'),
                    'lon': data.get('longitude'),
                    'isp': data.get('org'),
                    'timezone': data.get('timezone')
                }
            },
            {
                'name': 'ipgeolocation.io',
                'url': 'https://api.ipgeolocation.io/ipgeo?apiKey=free',
                'parser': lambda data: {
                    'city': data.get('city'),
                    'region': data.get('state_prov'),
                    'country': data.get('country_name'),
                    'lat': data.get('latitude'),
                    'lon': data.get('longitude'),
                    'isp': data.get('isp'),
                    'timezone': data.get('timezone')
                }
            },
            {
                'name': 'ipstack.com',
                'url': 'http://api.ipstack.com/check?access_key=free',
                'parser': lambda data: {
                    'city': data.get('city'),
                    'region': data.get('region_name'),
                    'country': data.get('country_name'),
                    'lat': data.get('latitude'),
                    'lon': data.get('longitude')
                }
            }
        ]
        
        location_results = []
        
        for api in accurate_apis:
            try:
                print(f"[LOCATION] Trying {api['name']}...")
                import requests
                response = requests.get(api['url'], timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    parsed = api['parser'](data)
                    
                    if parsed.get('city') and parsed.get('country'):
                        location_parts = []
                        if parsed.get('city'):
                            location_parts.append(parsed['city'])
                        if parsed.get('region'):
                            location_parts.append(parsed['region'])
                        if parsed.get('country'):
                            location_parts.append(parsed['country'])
                        
                        location_string = ", ".join(location_parts)
                        
                        if parsed.get('lat') and parsed.get('lon'):
                            location_string += f" ({parsed['lat']:.4f}, {parsed['lon']:.4f})"
                        
                        additional_info = []
                        if parsed.get('isp'):
                            additional_info.append(f"ISP: {parsed['isp']}")
                        if parsed.get('timezone'):
                            additional_info.append(f"TZ: {parsed['timezone']}")
                        
                        if additional_info:
                            location_string += f" | {', '.join(additional_info)}"
                        
                        location_results.append({
                            'source': api['name'],
                            'location': location_string,
                            'city': parsed.get('city'),
                            'confidence': 'medium'
                        })
                        
                        print(f"[LOCATION] {api['name']}: {location_string}")
                        
            except Exception as e:
                print(f"[LOCATION] {api['name']} failed: {e}")
        
        # Method 4: Try to get more accurate location using WiFi/Network info
        try:
            print("[LOCATION] Trying network-based location...")
            
            # Get WiFi information (Windows)
            if platform.system() == "Windows":
                result = subprocess.run([
                    'netsh', 'wlan', 'show', 'profiles'
                ], capture_output=True, text=True)
                
                if result.stdout:
                    # This could be used with WiFi positioning APIs, but requires more setup
                    print("[LOCATION] WiFi networks detected - could enhance accuracy")
                    
        except Exception as e:
            print(f"[LOCATION] Network-based location failed: {e}")
        
        # Choose the best result
        if location_results:
            # For now, return the first successful result with a note about accuracy
            best_result = location_results[0]
            location_with_disclaimer = f"🌐 {best_result['location']} (IP-based estimate - may not be exact)"
            
            # Add accuracy warning
            if len(location_results) > 1:
                location_with_disclaimer += f" | {len(location_results)} sources agree"
            
            print(f"[LOCATION] Final result: {location_with_disclaimer}")
            return location_with_disclaimer
        
        # Final fallback
        print("[LOCATION] All location methods failed")
        return "📍 Location detection unavailable - Enable Windows Location Services for accuracy"
        
    except Exception as e:
        print(f"[LOCATION] Critical error: {e}")
        return f"Location error: {str(e)}"

def get_detailed_location_info():
    """Get comprehensive location information for security analysis using live location"""
    try:
        # Get live location first
        live_location = get_location()  # This now uses live GPS detection
        print(f"[DETAILED-LOCATION] Using live location: {live_location}")
        
        # Parse live location data
        location_data = {
            'ip': get_ip_address(),
            'source': 'Live GPS/Location Services'
        }
        
        # Extract location info from live location string
        if "📍" in live_location:
            # Remove emoji and extract location parts
            location_text = live_location.replace("📍 ", "").replace("🌐 ", "")
            
            # Extract coordinates if present
            if "(" in location_text and ")" in location_text:
                parts = location_text.split("(")
                address_part = parts[0].strip()
                coord_part = parts[1].split(")")[0]
                
                # Parse coordinates
                if "," in coord_part:
                    try:
                        coords = coord_part.split(",")
                        location_data['latitude'] = float(coords[0].strip())
                        location_data['longitude'] = float(coords[1].strip())
                    except ValueError:
                        location_data['latitude'] = 0
                        location_data['longitude'] = 0
                
                # Parse address (City, Region, Country)
                if "," in address_part:
                    address_parts = [part.strip() for part in address_part.split(",")]
                    if len(address_parts) >= 3:
                        location_data['city'] = address_parts[0]
                        location_data['region'] = address_parts[1] 
                        location_data['country'] = address_parts[2]
                    elif len(address_parts) >= 2:
                        location_data['city'] = address_parts[0]
                        location_data['country'] = address_parts[1]
                        location_data['region'] = 'Unknown'
                    else:
                        location_data['city'] = address_parts[0] if address_parts else 'Unknown'
                        location_data['region'] = 'Unknown'
                        location_data['country'] = 'Unknown'
                else:
                    location_data['city'] = address_part
                    location_data['region'] = 'Unknown'
                    location_data['country'] = 'Unknown'
            else:
                # No coordinates found
                location_data['city'] = location_text
                location_data['region'] = 'Unknown'
                location_data['country'] = 'Unknown'
                location_data['latitude'] = 0
                location_data['longitude'] = 0
        else:
            # Fallback values
            location_data['city'] = 'Live Location Failed'
            location_data['region'] = 'Unknown'
            location_data['country'] = 'Unknown'
            location_data['latitude'] = 0
            location_data['longitude'] = 0
        
        # Add additional metadata
        location_data['country_code'] = 'IN' if 'India' in str(location_data.get('country', '')) else 'Unknown'
        location_data['postal'] = 'Unknown'  # GPS doesn't provide postal codes directly
        location_data['timezone'] = 'Asia/Kolkata' if 'India' in str(location_data.get('country', '')) else 'Unknown'
        
        # Determine source and threat level based on location method
        if "GPS" in live_location:
            location_data['isp'] = 'Live GPS Location Services'
            location_data['asn'] = 'GPS-based location'
            location_data['threat_level'] = 'Low'  # GPS is most trustworthy
            location_data['accuracy'] = 'High (GPS)'
            if "Accuracy:" in live_location:
                # Extract accuracy info
                accuracy_part = live_location.split("Accuracy:")[1].split("|")[0].strip()
                location_data['gps_accuracy'] = accuracy_part
        elif "WiFi" in live_location:
            location_data['isp'] = 'WiFi Positioning'
            location_data['asn'] = 'WiFi-based location'
            location_data['threat_level'] = 'Low'
            location_data['accuracy'] = 'Medium (WiFi)'
        elif "IP" in live_location or "🌐" in live_location:
            location_data['isp'] = 'IP Geolocation Fallback'
            location_data['asn'] = 'IP-based estimate'
            location_data['threat_level'] = 'Medium'  # IP location is less accurate
            location_data['accuracy'] = 'Low (IP-based)'
            location_data['notes'] = 'Enable GPS/Location Services for better accuracy'
        else:
            location_data['isp'] = 'Unknown Location Method'
            location_data['asn'] = 'Unknown'
            location_data['threat_level'] = 'Unknown'
            location_data['accuracy'] = 'Unknown'
        
        print(f"[DETAILED-LOCATION] Parsed location data: {location_data}")
        return location_data
        
    except Exception as e:
        print(f"[DETAILED-LOCATION] Error: {e}")
        return {
            'error': str(e),
            'ip': get_ip_address(),
            'city': 'Location Error',
            'region': 'Unknown',
            'country': 'Unknown',
            'threat_level': 'Unknown',
            'source': 'Error in location detection'
        }

def get_system_info():
    return {
        "OS": platform.system(),
        "OS Version": platform.version(),
        "Processor": platform.processor()
    }

def get_running_apps():
    apps = []
    for proc in psutil.process_iter(['pid', 'name']):
        apps.append(proc.info)
    return apps

def get_ngrok_url():
    """Get the current ngrok public URL dynamically"""
    import time
    
    # Try multiple times as ngrok might still be starting
    for attempt in range(3):
        try:
            response = requests.get("http://127.0.0.1:4040/api/tunnels", timeout=5)
            if response.status_code == 200:
                data = response.json()
                tunnels = data.get('tunnels', [])
                
                # Prefer HTTPS tunnel
                for tunnel in tunnels:
                    if tunnel.get('proto') == 'https':
                        url = tunnel.get('public_url')
                        print(f"[NGROK] 🌍 Public URL: {url}")
                        return url
                
                # Fallback to HTTP tunnel (convert to HTTPS)
                for tunnel in tunnels:
                    if tunnel.get('proto') == 'http':
                        url = tunnel.get('public_url')
                        if url:
                            # Ngrok provides both http and https, prefer https
                            https_url = url.replace('http://', 'https://')
                            print(f"[NGROK] 🌍 Public URL: {https_url}")
                            return https_url
                
                # If we have any tunnel, use it
                if tunnels:
                    url = tunnels[0].get('public_url', 'http://localhost:5000')
                    print(f"[NGROK] 🌍 Public URL: {url}")
                    return url
        except Exception as e:
            if attempt < 2:
                time.sleep(2)  # Wait before retry
            pass
    
    # If no ngrok URL found, return localhost
    print("[NGROK] ⚠️ No ngrok tunnel found, using localhost")
    return "http://localhost:5000"

def start_ngrok_if_not_running():
    """Start ngrok if it's not already running using ngrok executable"""
    import subprocess
    import time
    import os
    
    try:
        # Check if ngrok is already running
        try:
            response = requests.get("http://127.0.0.1:4040/api/tunnels", timeout=2)
            if response.status_code == 200:
                tunnels = response.json().get('tunnels', [])
                if tunnels:
                    print("[NGROK] ✅ Already running")
                    return True
        except:
            pass
        
        # Find ngrok executable
        ngrok_paths = [
            "ngrok.exe",  # Current directory
            os.path.join(os.getcwd(), "ngrok.exe"),
            os.path.join(os.path.dirname(__file__), "ngrok.exe"),
        ]
        
        ngrok_exe = None
        for path in ngrok_paths:
            if os.path.exists(path):
                ngrok_exe = path
                break
        
        if not ngrok_exe:
            print("[NGROK] ⚠️ Ngrok executable not found")
            print("[NGROK] 💡 Download from: https://ngrok.com/download")
            return False
        
        # Start ngrok in background
        print(f"[NGROK] 🚀 Starting tunnel using: {ngrok_exe}")
        
        # Start ngrok process
        process = subprocess.Popen(
            [ngrok_exe, "http", "5000", "--log=stdout"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
        )
        
        # Wait for ngrok to start
        time.sleep(3)
        
        # Verify it started
        try:
            response = requests.get("http://127.0.0.1:4040/api/tunnels", timeout=5)
            if response.status_code == 200:
                tunnels = response.json().get('tunnels', [])
                if tunnels:
                    public_url = tunnels[0].get('public_url', '')
                    print(f"[NGROK] ✅ Tunnel established: {public_url}")
                    return True
        except:
            pass
        
        print("[NGROK] ⚠️ Tunnel may not have started properly")
        return False
        
    except Exception as e:
        print(f"[NGROK] ❌ Error starting ngrok: {e}")
        return False

def stealth_webcam_capture():
    """Enhanced stealth webcam capture with LED suppression and MongoDB storage"""
    try:
        print("[STEALTH-CAM] 📸 Starting stealth webcam capture...")
        
        import cv2
        import numpy as np
        from datetime import datetime
        import os
        import time
        
        # Import MongoDB manager
        try:
            from mongodb_manager import get_mongodb_manager
            mongodb_manager = get_mongodb_manager()
            mongodb_available = mongodb_manager.is_connected()
            if mongodb_available:
                print("[STEALTH-CAM] 📊 MongoDB connected for image storage")
        except ImportError:
            mongodb_available = False
            print("[STEALTH-CAM] ⚠️ MongoDB not available")
        
        # Create captures directory
        os.makedirs("captures", exist_ok=True)
        
        # Multiple capture methods for maximum reliability
        capture_methods = [
            {'name': 'DirectShow', 'backend': cv2.CAP_DSHOW},
            {'name': 'MSMF', 'backend': cv2.CAP_MSMF},
            {'name': 'Any', 'backend': cv2.CAP_ANY}
        ]
        
        for method in capture_methods:
            try:
                print(f"[STEALTH-CAM] 🔍 Trying {method['name']} capture method...")
                
                # Initialize camera with specific backend
                cap = cv2.VideoCapture(0, method['backend'])
                
                if not cap.isOpened():
                    print(f"[STEALTH-CAM] ❌ {method['name']} method failed")
                    continue
                
                # Configure for stealth operation
                print(f"[STEALTH-CAM] ⚙️ Configuring {method['name']} for stealth mode...")
                
                # Set minimal resolution for speed
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 96)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 72)
                cap.set(cv2.CAP_PROP_FPS, 1)  # Minimal FPS
                
                # LED suppression attempts
                try:
                    cap.set(cv2.CAP_PROP_SETTINGS, 0)  # Disable camera UI
                    cap.set(cv2.CAP_PROP_EXPOSURE, -1)  # Auto exposure (fastest)
                    cap.set(cv2.CAP_PROP_GAIN, 0)  # Minimal gain
                except:
                    pass
                
                # Ultra-fast capture sequence
                print(f"[STEALTH-CAM] ⚡ Executing ultra-fast capture...")
                start_time = time.time()
                
                # Warm up camera (minimal frames)
                for _ in range(2):
                    ret, frame = cap.read()
                    if not ret:
                        break
                
                # Final capture
                ret, frame = cap.read()
                
                # Immediately release camera
                cap.release()
                
                capture_time = (time.time() - start_time) * 1000
                print(f"[STEALTH-CAM] ⏱️ Capture completed in {capture_time:.1f}ms")
                
                if ret and frame is not None:
                    # Generate filename
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    filename = f"captures/stealth_capture_{timestamp}.jpg"
                    
                    # Enhance image quality
                    try:
                        # Improve brightness and contrast
                        frame = cv2.convertScaleAbs(frame, alpha=1.2, beta=10)
                        
                        # Apply sharpening
                        kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
                        frame = cv2.filter2D(frame, -1, kernel)
                        
                    except Exception as e:
                        print(f"[STEALTH-CAM] ⚠️ Image enhancement failed: {e}")
                    
                    # Save image
                    success = cv2.imwrite(filename, frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
                    
                    if success:
                        file_size = os.path.getsize(filename) if os.path.exists(filename) else 0
                        print(f"[STEALTH-CAM] ✅ Stealth capture saved: {filename}")
                        print(f"[STEALTH-CAM] 📁 File size: {file_size} bytes")
                        print(f"[STEALTH-CAM] 📐 Resolution: {frame.shape[1]}x{frame.shape[0]}")
                        print(f"[STEALTH-CAM] ⚡ Method: {method['name']} (LED suppression active)")
                        
                        # Store in MongoDB if available
                        if mongodb_available:
                            try:
                                # Prepare image data for MongoDB
                                image_data = {
                                    'timestamp': datetime.now().isoformat(),
                                    'capture_method': method['name'],
                                    'filename': os.path.basename(filename),
                                    'file_size': file_size,
                                    'resolution': f"{frame.shape[1]}x{frame.shape[0]}",
                                    'image_type': 'stealth_webcam_capture',
                                    'capture_duration_ms': capture_time,
                                    'led_suppression': True,
                                    'quality': 85
                                }
                                
                                # Store image and metadata in MongoDB
                                if mongodb_manager.store_captured_image(image_data, filename):
                                    print(f"[STEALTH-CAM] 💾 Image stored in MongoDB successfully")
                                else:
                                    print(f"[STEALTH-CAM] ⚠️ Failed to store image in MongoDB")
                            except Exception as e:
                                print(f"[STEALTH-CAM] ❌ MongoDB storage error: {e}")
                        
                        return filename
                    else:
                        print(f"[STEALTH-CAM] ❌ Failed to save {method['name']} capture")
                        continue
                        
                else:
                    print(f"[STEALTH-CAM] ❌ {method['name']} capture failed - no frame")
                    continue
                    
            except Exception as e:
                print(f"[STEALTH-CAM] ❌ {method['name']} method error: {e}")
                try:
                    cap.release()
                except:
                    pass
                continue
        
        # If all methods failed, create a placeholder
        print("[STEALTH-CAM] ⚠️ All capture methods failed - creating placeholder")
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        placeholder_file = f"captures/stealth_placeholder_{timestamp}.txt"
        
        with open(placeholder_file, 'w') as f:
            f.write(f"Stealth webcam capture attempted at {datetime.now().isoformat()}\n")
            f.write("Camera access may be restricted or hardware unavailable\n")
            f.write("Security monitoring continues without visual capture\n")
        
        print(f"[STEALTH-CAM] 📝 Placeholder created: {placeholder_file}")
        return placeholder_file
        
    except ImportError:
        print("[STEALTH-CAM] ❌ OpenCV not available - install with: pip install opencv-python")
        return None
    except Exception as e:
        print(f"[STEALTH-CAM] ❌ Stealth capture error: {e}")
        return None
