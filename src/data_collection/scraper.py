import itertools


BASE_URL = "https://www.f1laps.com/setups/f12025/tracks/"
    

TRACKS = [
        'australia', 'china', 'japan', 'bahrain', 'saudi_arabia', 'miami', 
        'imola', 'monaco', 'spain', 'canada', 'austria', 'silverstone', 
        'spa', 'hungary', 'netherlands', 'monza', 'azerbaijan', 
        'singapore', 'usa', 'mexico', 'brazil', 'las_vegas', 'qatar', 'abudhabi'
]
    
TEAMS = [
        'alpine', 'astonmartin', 'ferrari', 'haas', 'kicksauber', 
        'mclaren', 'mercedes', 'rb', 'redbull', 'williams'
]
CONDITIONS = [1, 2]  # 1=dry, 2=wet
SESSIONS = [5, 6]    # 5=race, 6=time trial
CONTROLLERS = [1, 2] # 1=controller, 2=wheel


METRIC_MAP = {
        # Header (Purple Box)
        "Team": "team",
        "Lap time": "lap_time",
        "Session": "session",
        "Conditions": "conditions",
        "Steering": "steering",
        "Date": "date",
        # Aerodynamics
        "Front Wing": "front_wing",
        "Rear Wing": "rear_wing",
        # Transmission
        "Differential Adjustment On Throttle": "diff_on_throttle",
        "Differential Adjustment Off Throttle": "diff_off_throttle",
        "Engine Braking": "engine_braking",
        # Suspension Geometry
        "Front Camber": "front_camber",
        "Rear Camber": "rear_camber",
        "Front Toe": "front_toe",
        "Rear Toe": "rear_toe",
        # Suspension
        "Front Suspension": "front_suspension",
        "Rear Suspension": "rear_suspension",
        "Front Anti-Roll Bar": "front_anti_roll_bar",
        "Rear Anti-Roll Bar": "rear_anti_roll_bar",
        "Front Ride Height": "front_ride_height",
        "Rear Ride Height": "rear_ride_height",
        # Brakes (HTML uses "Break")
        "Break Pressure": "brake_pressure",
        "Front Break Bias": "front_brake_bias",
        # Tyres
        "Front Right Tyre Pressure": "tyre_pressure_fr",
        "Front Left Tyre Pressure": "tyre_pressure_fl",
        "Rear Right Tyre Pressure": "tyre_pressure_rr",
        "Rear Left Tyre Pressure": "tyre_pressure_rl",
}



LAPTIME_AVERAGES_URL = "https://www.f1laps.com/articles/f12025/track-laptime-averages/"











def generate_scrape_urls():
    """
    Generates a list of all URL combinations for f1laps.com setups.
    """
    all_urls = []
    
    # Use itertools.product to get the Cartesian product (all combinations)
    all_combinations = itertools.product(
        TRACKS, 
        CONDITIONS, 
        TEAMS, 
        CONTROLLERS, 
        SESSIONS
    )
    
    # 3. Build the URL for each combination
    for (track, condition, team, controller, session) in all_combinations:
        
        # Format the URL as per your example
        url = (
            f"{BASE_URL}{track}/"
            f"?conditions={condition}"
            f"&team={team}"
            f"&controller={controller}"
            f"&session={session}"
        )
        all_urls.append(url)
        
    return all_urls



















import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time

def get_setup_urls_from_page(page_url):
    """
    Scrapes a single f1laps.com track page and returns a list of
    all individual setup URLs found on it.
    
    Args:
        page_url (str): The URL of the page to scrape (one of the 1,920).
        
    Returns:
        list: A list of full, absolute URLs to the individual setup pages.
              Returns an empty list [] if an error occurs or no setups are found.
    """
    
    # Use a set to store links to prevent duplicates
    found_links_set = set()
    
    try:
        # 1. Fetch the page. A User-Agent is polite and avoids being blocked.
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(page_url, headers=headers, timeout=10)
        
        # This will raise an HTTPError for 4xx/5xx responses (like 404 Not Found)
        response.raise_for_status()
        
    except requests.exceptions.RequestException as e:
        # This catches connection errors, timeouts, and HTTP errors (404, 503, etc.)
        # This fulfills your "if url is invalid" requirement.
        print(f"❌ Error: URL is invalid or could not be reached: {page_url}\n   ({e})")
        return []

    # 2. Parse the HTML
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 3. Find all links on the page that have an 'href' attribute
    all_links = soup.find_all('a', href=True)
    
    for link in all_links:
        href = link['href']
        
        # 4. This is the core logic:
        # We assume a setup link contains '/setups/f12025/' (like your example)
        # but does NOT contain '/tracks/' (which are just navigation links).
        if '/setups/f12025/' in href and '/tracks/' not in href:
            
            # 5. Handle relative vs. absolute URLs (your question #3)
            # urljoin will safely combine the base URL with the href.
            # - If href is "/setups/...", it becomes "https://.../setups/..."
            # - If href is "https://.../setups/...", it stays the same.
            full_url = urljoin(page_url, href)
            found_links_set.add(full_url)
            
    # 6. Handle the "no setups found" requirement
    if not found_links_set:
        print(f"⚠️ Info: URL is valid, but no setups were found: {page_url}")
        return []
        
    # Convert the set back to a list for the final output
    return list(found_links_set)








import pandas as pd
from urllib.parse import urlparse, parse_qs

def analyze_target_urls(scrape_targets):
    """
    Transforms the raw scrape_targets dictionary into a clean pandas DataFrame
    ready for analysis.
    
    Args:
        scrape_targets (dict): The dictionary where keys are filter URLs 
                               and values are lists of setup URLs.
    
    Returns:
        pd.DataFrame: A DataFrame where each row is a filter combination
                      and columns are the filter parameters and the setup count.
    """
    
    # --- 1. First, map to counts (as you requested) ---
    # This creates a simple dict like: {url: 5, url: 10, ...}
    setup_counts = {url: len(setups) for url, setups in scrape_targets.items()}

    # Define human-readable mappings
    conditions_map = {1: 'dry', 2: 'wet'}
    session_map = {5: 'race', 6: 'time_trial'}
    controller_map = {1: 'controller', 2: 'wheel'}
    
    parsed_data = []
    
    # --- 2. Parse each URL to build the DataFrame data ---
    for url, count in setup_counts.items():
        try:
            parsed_url = urlparse(url)
            
            # Extract track from the path: '/setups/f12025/tracks/spa/'
            track = parsed_url.path.split('/')[4] 
            
            # Parse the query parameters
            # parse_qs returns a dict like {'conditions': ['1'], 'team': ['redbull']}
            params = parse_qs(parsed_url.query)
            
            # Build a flat dictionary for this row
            row_data = {
                'track': track,
                'team': params['team'][0],
                'conditions': conditions_map[int(params['conditions'][0])],
                'session': session_map[int(params['session'][0])],
                'controller': controller_map[int(params['controller'][0])],
                'count': count  # This is the count you wanted
            }
            
            parsed_data.append(row_data)
            
        except Exception as e:
            print(f"❌ Error parsing URL: {url}\n   ({e})")
            
    # --- 3. Create the final DataFrame ---
    df = pd.DataFrame(parsed_data)
    
    # Re-order columns for clarity
    column_order = ['track', 'team', 'conditions', 'session', 'controller', 'count']
    
    return df[column_order]











def _clean_value(text):
    """
    Helper function to clean raw scraped text into a number or string.
    - " 30% " -> 30 (int)
    - " -3.40° " -> -3.40 (float)
    - " 23 " -> 23 (int)
    - "  Dry " -> "Dry" (str)
    - " 1:13.706 " -> "1:13.706" (str)
    """
    if text is None:
        return None
    
    # Remove %, °, and non-breaking spaces, then strip whitespace
    try:
        text = text.replace('°', '').replace('%', '').replace('\u00a0', '').strip()
    except AttributeError:
        # If text is already a number (unlikely from scraping), just return it
        return text

    # Try to convert to int
    try:
        return int(text)
    except ValueError:
        pass
        
    # Try to convert to float
    try:
        return float(text)
    except ValueError:
        pass
        
    # If all else fails, return the cleaned string
    return text





def scrape_setup_page(url): # This is your renamed scrape_setup_details
    """
    Fetches a single setup page from f1laps.com and scrapes all
    metrics into a clean, flat dictionary.
    
    with 429 Rate-Limit Handling 
    """
    
    # Initialize the output dictionary with None
    setup_data = {key: None for key in METRIC_MAP.values()}
    setup_data['url'] = url 

    # Fetch and Parse the Page
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers, timeout=15)
        
        # --- 429 Rate Limit Handling ---
        if response.status_code == 429:
            print(f"⚠️ 429 Error (Setup Page): Rate-limited. Sleeping 5 mins...")
            time.sleep(300) 
            # Retry once
            response = requests.get(url, headers=headers, timeout=15)
        
        response.raise_for_status() # Check for other errors
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error (Setup Page): URL invalid: {url}\n   ({e})")
        return None 

    soup = BeautifulSoup(response.text, 'html.parser')

    # Strategy 1: Scrape the Header (Purple Box)
    header_box = soup.find('div', class_='bg-indigo-600')
    if header_box:
        all_dts = header_box.find_all('dt')
        for dt in all_dts:
            label = dt.get_text(strip=True)
            if label in METRIC_MAP:
                value_tag = dt.find_next_sibling('dd')
                if value_tag:
                    value = value_tag.get_text(strip=True)
                    setup_data[METRIC_MAP[label]] = _clean_value(value)

    # Strategy 2: Scrape the Setup Body
    component_boxes = soup.find_all('div', class_='rounded-lg')
    for box in component_boxes:
        all_dts = box.find_all('dt')
        for dt in all_dts:
            label = dt.get_text(strip=True)
            if label in METRIC_MAP:
                value_tag = dt.find_next_sibling('dd', class_='text-right')
                if value_tag:
                    value = value_tag.get_text(strip=True)
                    setup_data[METRIC_MAP[label]] = _clean_value(value)
                    
    return setup_data






















def scrape_laptime_averages(url=LAPTIME_AVERAGES_URL):
    """
    Scrapes a specific URL for its HTML tables, extracts the first one,
    and returns it as a pandas DataFrame.
    """
    print(f"Attempting to scrape table from: {url}")
    
    # Use a User-Agent to be polite
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching URL: {e}")
        return None

    try:
        # pd.read_html() scans the HTML and returns a LIST of all tables found
        tables_list = pd.read_html(response.text)
        
    except ValueError:
        print("⚠️ Error: No tables were found on the page.")
        return None

    if not tables_list:
        print("⚠️ Error: No tables were found on the page.")
        return None

    # The table we want is the first one on the page
    laptime_df = tables_list[0]
    
    print("✅ Successfully parsed table into a DataFrame.")
    return laptime_df