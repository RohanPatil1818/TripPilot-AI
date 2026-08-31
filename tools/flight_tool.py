import os
import re
import certifi
import airportsdata
import dotenv
import pycountry
import requests
from dotenv import load_dotenv

load_dotenv()

# to Avoid path issues
os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

API_KEY = os.getenv("AVIATIONSTACK_API_KEY")

# Default origin when user says only destination eg. japan trip
DEFAULT_ORIGIN_DATA = os.getenv("DEFAULT_ORIGIN_DATA", "IND")

BASE_URL = "http://api.aviationstack.com/v1/flights"

AIRPORTS = airportsdata.load("IATA")  # Load IATA airport data

country_aliases = {
    # United States
    "usa": "US",
    "u.s.a": "US",
    "u.s.": "US",
    "us": "US",
    "america": "US",
    "united states": "US",
    "united states of america": "US",

    # United Kingdom
    "uk": "GB",
    "u.k.": "GB",
    "u.k": "GB",
    "britain": "GB",
    "great britain": "GB",
    "england": "GB",
    "united kingdom": "GB",

    # India
    "india": "IN",
    "bharat": "IN",
    "hindustan": "IN",
    "republic of india": "IN",

    # Canada
    "canada": "CA",
    "can": "CA",

    # Australia
    "australia": "AU",
    "aus": "AU",
    "commonwealth of australia": "AU",

    # Germany
    "germany": "DE",
    "german": "DE",
    "deutschland": "DE",
    "federal republic of germany": "DE",

    # France
    "france": "FR",
    "french republic": "FR",

    # Italy
    "italy": "IT",
    "italia": "IT",
    "italian republic": "IT",

    # Spain
    "spain": "ES",
    "españa": "ES",
    "espana": "ES",
    "kingdom of spain": "ES",

    # China
    "china": "CN",
    "prc": "CN",
    "p.r.c.": "CN",
    "people's republic of china": "CN",

    # Japan
    "japan": "JP",
    "japanese": "JP",
    "nippon": "JP",

    # South Korea
    "south korea": "KR",
    "korea": "KR",
    "republic of korea": "KR",
    "rok": "KR",

    # Russia
    "russia": "RU",
    "russian federation": "RU",
    "russian": "RU",

    # Brazil
    "brazil": "BR",
    "brasil": "BR",
    "federative republic of brazil": "BR",

    # Mexico
    "mexico": "MX",
    "méxico": "MX",
    "mexican republic": "MX",

    # United Arab Emirates
    "uae": "AE",
    "u.a.e.": "AE",
    "united arab emirates": "AE",
    "emirates": "AE",

    # Saudi Arabia
    "saudi arabia": "SA",
    "ksa": "SA",
    "k.s.a.": "SA",
    "kingdom of saudi arabia": "SA",

    # Singapore
    "singapore": "SG",
    "sg": "SG",
    "republic of singapore": "SG",

    # Switzerland
    "switzerland": "CH",
    "swiss": "CH",
    "swiss confederation": "CH",

    # Netherlands
    "netherlands": "NL",
    "holland": "NL",
    "dutch": "NL",

    # Belgium
    "belgium": "BE",
    "belgian": "BE",
    "kingdom of belgium": "BE",

    # Austria
    "austria": "AT",
    "austrian republic": "AT",

    # Poland
    "poland": "PL",
    "polska": "PL",
    "polish republic": "PL",

    # Czech Republic
    "czech republic": "CZ",
    "czechia": "CZ",
    "czech": "CZ",

    # Portugal
    "portugal": "PT",
    "portuguese republic": "PT",

    # Ireland
    "ireland": "IE",
    "irish republic": "IE",
    "republic of ireland": "IE",

    # New Zealand
    "new zealand": "NZ",
    "nz": "NZ",
    "aotearoa": "NZ",

    # South Africa
    "south africa": "ZA",
    "rsa": "ZA",
    "republic of south africa": "ZA",

    # Egypt
    "egypt": "EG",
    "arab republic of egypt": "EG",

    # Turkey
    "turkey": "TR",
    "türkiye": "TR",
    "turkiye": "TR",
    "republic of turkey": "TR",

    # Israel
    "israel": "IL",
    "state of israel": "IL",

    # Pakistan
    "pakistan": "PK",
    "islamic republic of pakistan": "PK",

    # Bangladesh
    "bangladesh": "BD",
    "people's republic of bangladesh": "BD",

    # Nepal
    "nepal": "NP",
    "federal democratic republic of nepal": "NP",

    # Sri Lanka
    "sri lanka": "LK",
    "srilanka": "LK",
    "ceylon": "LK",

    # Malaysia
    "malaysia": "MY",
    "malaysian federation": "MY",

    # Indonesia
    "indonesia": "ID",
    "republic of indonesia": "ID",

    # Thailand
    "thailand": "TH",
    "kingdom of thailand": "TH",

    # Vietnam
    "vietnam": "VN",
    "viet nam": "VN",
    "socialist republic of vietnam": "VN",

    # Philippines
    "philippines": "PH",
    "the philippines": "PH",
    "republic of the philippines": "PH",

    # Greece
    "greece": "GR",
    "hellas": "GR",
    "hellenic republic": "GR",

    # Sweden
    "sweden": "SE",
    "kingdom of sweden": "SE",

    # Norway
    "norway": "NO",
    "kingdom of norway": "NO",

    # Denmark
    "denmark": "DK",
    "kingdom of denmark": "DK",

    # Finland
    "finland": "FI",
    "republic of finland": "FI",

    # Iceland
    "iceland": "IS",
    "republic of iceland": "IS",

    # Ukraine
    "ukraine": "UA",
    "ukrainian republic": "UA",

    # Romania
    "romania": "RO",
    "republic of romania": "RO",

    # Hungary
    "hungary": "HU",
    "hungarian republic": "HU",

    # Czech Republic
    "czech republic": "CZ",
    "czechia": "CZ",

    # Slovakia
    "slovakia": "SK",
    "slovak republic": "SK",

    # Croatia
    "croatia": "HR",
    "republic of croatia": "HR",

    # Serbia
    "serbia": "RS",
    "republic of serbia": "RS",

    # Bulgaria
    "bulgaria": "BG",
    "republic of bulgaria": "BG",

    # Argentina
    "argentina": "AR",
    "argentine republic": "AR",

    # Chile
    "chile": "CL",
    "republic of chile": "CL",

    # Colombia
    "colombia": "CO",
    "republic of colombia": "CO",

    # Peru
    "peru": "PE",

    # Nigeria
    "nigeria": "NG",
    "federal republic of nigeria": "NG",

    "republic of kenya": "KE",

    # Morocco
    "morocco": "MA",
    "kingdom of morocco": "MA",

    # Ghana
    "ghana": "GH",
    "republic of ghana": "GH",

    # Qatar
    "qatar": "QA",
    "state of qatar": "QA",

    # Kuwait
    "kuwait": "KW",
    "state of kuwait": "KW",

    # Bahrain
    "bahrain": "BH",
    "kingdom of bahrain": "BH",

    # Oman
    "oman": "OM",
    "sultanate of oman": "OM",

    # Luxembourg
    "luxembourg": "LU",
    "grand duchy of luxembourg": "LU",

    # Estonia
    "estonia": "EE",
    "republic of estonia": "EE",

    # Latvia
    "latvia": "LV",
    "republic of latvia": "LV",

    # Lithuania
    "lithuania": "LT",
    "republic of lithuania": "LT",
}

# Country Main Airports
country_main_airport = {
    "usa": "JFK",
    "uk": "LHR",
    "india": "DEL",
    "canada": "YYZ",
    "australia": "SYD",
    "germany": "FRA",
    "france": "CDG",
    "italy": "FCO",
    "spain": "MAD",
    "china": "PEK",
    "japan": "NRT",
    "south korea": "ICN",
    "russia": "SVO",
    "brazil": "GRU",
    "mexico": "MEX",
    "uae": "DXB",
    "saudi arabia": "RUH",
    "singapore": "SIN",
    "switzerland": "ZRH",
    "netherlands": "AMS",
    "belgium": "BRU",
    "austria": "VIE",
    "poland": "WAW",
    "czech republic": "PRG",
    "portugal": "LIS",
    "ireland": "DUB",
    "new zealand": "AKL",
    "south africa": "JNB",
    "egypt": "CAI",
    "turkey": "IST",
    "israel": "TLV",
    "pakistan": "ISB",
    "bangladesh": "DAC",
    "nepal": "KTM",
    "sri lanka": "CMB",
    "malaysia": "KUL",
    "indonesia": "CGK",
    "thailand": "BKK",
    "vietnam": "HAN",
    "philippines": "MNL",
    "greece": "ATH",
    "sweden": "ARN",
    "norway": "OSL",
    "denmark": "CPH",
    "finland": "HEL",
    "iceland": "KEF",
    "ukraine": "KBP",
    "romania": "OTP",
    "hungary": "BUD",
    "slovakia": "BTS",
    "croatia": "ZAG",
    "serbia": "BEG",
    "bulgaria": "SOF",
    "argentina": "EZE",
    "chile": "SCL",
    "colombia": "BOG",
    "peru": "LIM",
    "nigeria": "LOS",
    "kenya": "NBO",
    "morocco": "CMN",
    "ghana": "ACC",
    "qatar": "DOH",
    "kuwait": "KWI",
    "bahrain": "BAH",
    "oman": "MCT",
    "luxembourg": "LUX",
    "estonia": "TLL",
    "latvia": "RIX",
    "lithuania": "VNO",
}

# City main Airports
city_main_airport = {
    "new york": "JFK",
    "london": "LHR",
    "mumbai": "BOM",
    "delhi": "DEL",
    "bangalore": "BLR",
    "bengaluru": "BLR",
    "kolkata": "CCU",
    "chennai": "MAA",
    "hyderabad": "HYD",
    "pune": "PNQ",
    "ahmedabad": "AMD",
    "dubai": "DXB",
    "abu dhabi": "AUH",
    "doha": "DOH",
    "singapore": "SIN",
    "tokyo": "HND",
    "osaka": "KIX",
    "beijing": "PEK",
    "shanghai": "PVG",
    "hong kong": "HKG",
    "seoul": "ICN",
    "bangkok": "BKK",
    "kuala lumpur": "KUL",
    "jakarta": "CGK",
    "manila": "MNL",
    "hanoi": "HAN",
    "ho chi minh city": "SGN",
    "sydney": "SYD",
    "melbourne": "MEL",
    "auckland": "AKL",
    "toronto": "YYZ",
    "vancouver": "YVR",
    "montreal": "YUL",
    "los angeles": "LAX",
    "san francisco": "SFO",
    "chicago": "ORD",
    "washington": "DCA",
    "boston": "BOS",
    "miami": "MIA",
    "las vegas": "LAS",
    "seattle": "SEA",
    "atlanta": "ATL",
    "dallas": "DFW",
    "houston": "IAH",
    "mexico city": "MEX",
    "sao paulo": "GRU",
    "rio de janeiro": "GIG",
    "buenos aires": "EZE",
    "santiago": "SCL",
    "lima": "LIM",
    "bogota": "BOG",
    "london": "LHR",
    "paris": "CDG",
    "frankfurt": "FRA",
    "berlin": "BER",
    "munich": "MUC",
    "amsterdam": "AMS",
    "brussels": "BRU",
    "zurich": "ZRH",
    "vienna": "VIE",
    "rome": "FCO",
    "milan": "MXP",
    "madrid": "MAD",
    "barcelona": "BCN",
    "lisbon": "LIS",
    "dublin": "DUB",
    "copenhagen": "CPH",
    "stockholm": "ARN",
    "oslo": "OSL",
    "helsinki": "HEL",
    "athens": "ATH",
    "istanbul": "IST",
    "moscow": "SVO",
    "warsaw": "WAW",
    "prague": "PRG",
    "budapest": "BUD",
    "bucharest": "OTP",
    "zagreb": "ZAG",
    "belgrade": "BEG",
    "sofia": "SOF",
    "luxembourg": "LUX",
    "cairo": "CAI",
    "johannesburg": "JNB",
    "cape town": "CPT",
    "nairobi": "NBO",
    "lagos": "LOS",
    "casablanca": "CMN",
    "riyadh": "RUH",
    "jeddah": "JED",
    "kuwait city": "KWI",
    "manama": "BAH",
    "muscat": "MCT",
    "tel aviv": "TLV",
    "islamabad": "ISB",
    "karachi": "KHI",
    "lahore": "LHE",
    "dhaka": "DAC",
    "kathmandu": "KTM",
    "colombo": "CMB",
}

# Cleaning the text
def clean_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-zA-Z0-9\s]", "", text)  # Remove special characters
    text = re.sub(r"\s+", " ", text)  # Replace multiple spaces with a single space
    stop_words = [
        "slight", "flights", "ticket", "tickets", "trip", "travel",
        "plan", "complete", "days", "day", "including", "hotel",
        "hostels", "sightseeing", "under", "budget", "info", "information"
    ]
    words = [w for w in text.split() if w not in stop_words]
    return " ".join(words).strip()

def country_name_to_code(text:str):
    text = clean_text(text)

    if text in country_aliases:
        return country_aliases[text]

    try:
        country = pycountry.countries.lookup(text)
        return country.alpha_2
    except LookupError:
        pass

# Detect country name inside longer text
    for country in pycountry.countries:
        country_name = country.name.lower()
        if country_name in text:
            return country.alpha_2

    for alias, code in country_aliases.items():
        if alias in text:
            return code

    return None


# based on country give  airport code
def airport_country_matches(airport: dict, country_code: str) -> bool:
    airport_country = str(airport.get("country", "")).upper().strip()

    if airport_country == country_code:
        return True

    try:
        country = pycountry.countries.get(allpha_2=country_code)
        if country and airport_country.lower() == country.name.lower():
            return True
    except Exception:
        pass

    return False



def get_best_airport_for_country(country_code: str):
    preferred = city_main_airport.get(country_code)

    if preferred and preferred in AIRPORTS:
        return preferred

    candidates = []

    for iata, airport in AIRPORTS.items():
        if not iata:
            continue

        if airport_country_matches(airport, country_code):
            name = str(airport.get("name", "")).lower()
            city = str(airport.get("city", "")).lower()

            score = 0
            if "international" in name:
                score += 50
            if "intl" in name:
                score += 40
            if "capital" in name:
                score += 20
            if city:
                score+=5

            candidates.append((score, iata))

    if not candidates:
        return None

    candidates.sort(reverse=True)
    return candidates[0][1] # Return the IATA code of the best airport


def resolve_location_to_iata(location: str):
    """
    converts country/city/airport/iata into iata code

    Examples:
    Bangladesh -> DAC
    Japan -> NRT
    Tokyo -> NRT
    Dhaka -> DAC
    DAC -> DAC
    """

    if not location:
        return None

    raw_location = location.strip()

    # Direct IATA code
    if re.fullmatch(r"[A-Z]{3}", raw_location):
        code = raw_location.upper()
        if code in AIRPORTS:
            return code

    location_clean = clean_text(raw_location)

    if not location_clean:
        return None

    # city prefered airport
    if location_clean in city_main_airport:
        return city_main_airport[location_clean]

    # Counrty prefered airport
    country_code = country_name_to_code(location_clean)
    if country_code:
        airport = get_best_airport_for_country(country_code)
        if airport:
            return airport

    # Exact city match for the airports database
    city_matches = []

    for iata, airport in AIRPORTS.items():
        city = str(airport.get("city", "")).lower().strip()
        name = str(airport.get("name", "")).lower().strip()

        score = 0
        if city == location_clean:
            score += 100
        elif location_clean in city:
            score += 70

        if location_clean in name:
            score += 50
        if "international" in name:
            score += 10

    if city_matches:
        city_matches.sort(reverse=True)
        return city_matches[0][1]

    return None


def find_location_mentions(query: str):
    """
    Finds country or city names inside a natural language query.
    """

    q = query.lower()
    mentions = []

    # Country aliases
    for alias in country_aliases:
        if re.search(rf"\b{re.escape(alias)}\b", q):
            mentions.append(alias)

    # Country names from pycountry
    for country in pycountry.countries:
        name = country.name.lower()
        if len(name) >= 4 and re.search(rf"\b{re.escape(name)}\b", q):
            mentions.append(name)

    # City names from our preferred city map
    for city in city_main_airport:
        if re.search(rf"\b{re.escape(city)}\b", q):
            mentions.append(city)

    # Remove duplicate while keeping order
    unique_mentions = []
    for item in mentions:
        if item not in unique_mentions:
            unique_mentions.append(item)

    return unique_mentions


def parse_route(query: str):
    """
    Returns:
    dep_iata, arr_iata

    Can return:
    None, None  -> global live flights
    DAC, NRT    -> filtered route
    DAC, None   -> all flights from DAC
    None, NRT   -> all flights to NRT
    """

    q = query.strip()
    q_lower = q.lower()

    # Global / all-country query
    global_keywords = [
        "all country",
        "all countries",
        "global flight",
        "global flights",
        "all flight",
        "all flights",
        "worldwide flight",
        "worldwide flights",
    ]

    if any(keyword in q_lower for keyword in global_keywords):
        return None, None

    # Direct IATA code route: DAC to NRT
    codes = re.findall(r"\b[A-Z]{3}\b", q)

    if len(codes) >= 2:
        dep = codes[0].upper()
        arr = codes[1].upper()
        return dep, arr

    # Pattern: from X to Y
    match = re.search(
        r"\bfrom\s+(.+?)\s+\bto\s+(.+?)(?:\s+(?:on|for|under|including|with|in|at)\b|[.!?]|$)",
        q_lower,
    )

    if match:
        origin_text = match.group(1)
        dest_text = match.group(2)

        dep_iata = resolve_location_to_iata(origin_text)
        arr_iata = resolve_location_to_iata(dest_text)

        return dep_iata, arr_iata

    # Pattern: to Y from X
    match = re.search(
        r"\bto\s+(.+?)\s+\bfrom\s+(.+?)(?:\s+(?:on|for|under|including|with|in|at)\b|[.!?]|$)",
        q_lower,
    )

    if match:
        dest_text = match.group(1)
        origin_text = match.group(2)

        dep_iata = resolve_location_to_iata(origin_text)
        arr_iata = resolve_location_to_iata(dest_text)

        return dep_iata, arr_iata

    # Pattern: flights from X
    match = re.search(r"\bfrom\s+(.+?)(?:[.!?]|$)", q_lower)

    if match:
        origin_text = match.group(1)
        dep_iata = resolve_location_to_iata(origin_text)
        return dep_iata, None

    # Pattern: flights to X
    match = re.search(r"\bto\s+(.+?)(?:[.!?]|$)", q_lower)

    if match:
        dest_text = match.group(1)
        arr_iata = resolve_location_to_iata(dest_text)
        return None, arr_iata

    # Fallback: find country/city mentions
    mentions = find_location_mentions(q)

    if len(mentions) >= 2:
        dep_iata = resolve_location_to_iata(mentions[0])
        arr_iata = resolve_location_to_iata(mentions[1])
        return dep_iata, arr_iata

    if len(mentions) == 1:
        arr_iata = resolve_location_to_iata(mentions[0])
        return DEFAULT_ORIGIN_DATA, arr_iata

    return None, None


def format_flight(flight: dict):
    airline = flight.get("airline", {}).get("name") or "Unknown airline"
    flight_number = flight.get("flight", {}).get("iata") or "Unknown flight number"
    status = flight.get("flight_status") or "Unknown"

    dep = flight.get("departure", {}) or {}
    arr = flight.get("arrival", {}) or {}

    dep_airport = dep.get("airport") or "Unknown departure airport"
    dep_iata = dep.get("iata") or "Unknown"
    dep_terminal = dep.get("terminal") or "N/A"
    dep_gate = dep.get("gate") or "N/A"
    dep_scheduled = dep.get("scheduled") or "Unknown"
    dep_delay = dep.get("delay")
    dep_delay_text = f"{dep_delay} minutes" if dep_delay is not None else "N/A"

    arr_airport = arr.get("airport") or "Unknown arrival airport"
    arr_iata = arr.get("iata") or "Unknown"
    arr_terminal = arr.get("terminal") or "N/A"
    arr_gate = arr.get("gate") or "N/A"
    arr_scheduled = arr.get("scheduled") or "Unknown"
    arr_delay = arr.get("delay")
    arr_delay_text = f"{arr_delay} minutes" if arr_delay is not None else "N/A"

    return f"""
Airline: {airline}
Flight: {flight_number}
Status: {status}

Departure:
- Airport: {dep_airport}
- IATA: {dep_iata}
- Terminal: {dep_terminal}
- Gate: {dep_gate}
- Scheduled: {dep_scheduled}
- Delay: {dep_delay_text}

Arrival:
- Airport: {arr_airport}
- IATA: {arr_iata}
- Terminal: {arr_terminal}
- Gate: {arr_gate}
- Scheduled: {arr_scheduled}
- Delay: {arr_delay_text}
""".strip()


def search_flights(query: str, limit: int = 10):
    if not API_KEY:
        return (
            "Flight API error: AVIATIONSTACK_API_KEY is missing.\n"
            "Please add this in your .env file:\n"
            "AVIATIONSTACK_API_KEY=your_api_key_here"
        )

    dep_iata, arr_iata = parse_route(query)

    params = {
        "access_key": API_KEY,
        "limit": min(limit, 100),
    }

    if dep_iata:
        params["dep_iata"] = dep_iata

    if arr_iata:
        params["arr_iata"] = arr_iata

    try:
        response = requests.get(BASE_URL, params=params, timeout=30)
        data = response.json()
    except requests.exceptions.RequestException as e:
        return f"Flight API request failed: {e}"
    except ValueError:
        return "Flight API returned invalid JSON."

    if "error" in data:
        error = data["error"]
        return (
            "Flight API error:\n"
            f"Code: {error.get('code', 'Unknown')}\n"
            f"Message: {error.get('message', 'Unknown error')}"
        )

    flight_data = data.get("data", [])

    if not flight_data:
        route_text = ""

        if dep_iata and arr_iata:
            route_text = f" for route {dep_iata} to {arr_iata}"
        elif dep_iata:
            route_text = f" from {dep_iata}"
        elif arr_iata:
            route_text = f" to {arr_iata}"

        return (
            f"No live flight data found{route_text}.\n\n"
            "Note: AviationStack provides live/status flight data, not ticket prices. "
            "For actual fare prices, use a flight-pricing API such as Amadeus."
        )

    route_info = "Global live flights"

    if dep_iata and arr_iata:
        route_info = f"Live flights from {dep_iata} to {arr_iata}"
    elif dep_iata:
        route_info = f"Live flights from {dep_iata}"
    elif arr_iata:
        route_info = f"Live flights to {arr_iata}"

    formatted_flights = [format_flight(flight) for flight in flight_data[:limit]]

    return f"{route_info}\n\n" + "\n\n---\n\n".join(formatted_flights)


if __name__ == "__main__":
    print(search_flights("Plan a 7 days Japan trip from India"))
    print("\n" + "=" * 80 + "\n")
    print(search_flights("all country flight info"))