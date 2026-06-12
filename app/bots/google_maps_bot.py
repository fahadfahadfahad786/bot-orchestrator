import os
import json
import random
import time
from typing import List, Dict, Any


DEMO_BUSINESSES = [
    {"name": "Joe's Pizza", "address": "123 Broadway, New York, NY 10001", "phone": "(212) 555-1234", "website": "", "rating": 4.8, "reviews_count": 1543, "has_website": False, "categories": ["restaurant", "pizza"]},
    {"name": "Brooklyn Bites", "address": "456 5th Ave, Brooklyn, NY 11215", "phone": "(718) 555-2345", "website": "", "rating": 4.5, "reviews_count": 892, "has_website": False, "categories": ["restaurant", "american"]},
    {"name": "Sunrise Cafe", "address": "789 Park Ave, New York, NY 10021", "phone": "(212) 555-3456", "website": "https://sunrisecafe.com", "rating": 4.2, "reviews_count": 334, "has_website": True, "categories": ["cafe", "breakfast"]},
    {"name": "The Green Fork", "address": "321 Lexington Ave, New York, NY 10016", "phone": "(212) 555-4567", "website": "", "rating": 4.6, "reviews_count": 2210, "has_website": False, "categories": ["restaurant", "vegan"]},
    {"name": "Midtown Grill", "address": "654 7th Ave, New York, NY 10036", "phone": "(212) 555-5678", "website": "https://midtowngrill.com", "rating": 3.9, "reviews_count": 567, "has_website": True, "categories": ["restaurant", "american"]},
    {"name": "Sushi World", "address": "987 Madison Ave, New York, NY 10022", "phone": "(212) 555-6789", "website": "", "rating": 4.7, "reviews_count": 1120, "has_website": False, "categories": ["restaurant", "japanese", "sushi"]},
    {"name": "Corner Bakery", "address": "147 W 57th St, New York, NY 10019", "phone": "(212) 555-7890", "website": "", "rating": 4.4, "reviews_count": 445, "has_website": False, "categories": ["bakery", "cafe"]},
    {"name": "Spice Route", "address": "258 E 14th St, New York, NY 10003", "phone": "(212) 555-8901", "website": "https://spiceroute.nyc", "rating": 4.3, "reviews_count": 789, "has_website": True, "categories": ["restaurant", "indian"]},
    {"name": "Harbor Seafood", "address": "369 South St, New York, NY 10038", "phone": "(212) 555-9012", "website": "", "rating": 4.6, "reviews_count": 1678, "has_website": False, "categories": ["restaurant", "seafood"]},
    {"name": "La Bella Italia", "address": "741 Mulberry St, New York, NY 10012", "phone": "(212) 555-0123", "website": "", "rating": 4.5, "reviews_count": 932, "has_website": False, "categories": ["restaurant", "italian"]},
    {"name": "Tex Mex House", "address": "852 Amsterdam Ave, New York, NY 10025", "phone": "(212) 555-1357", "website": "https://texmexhouse.com", "rating": 4.1, "reviews_count": 421, "has_website": True, "categories": ["restaurant", "mexican"]},
    {"name": "Dragon Palace", "address": "963 Mott St, New York, NY 10013", "phone": "(212) 555-2468", "website": "", "rating": 4.3, "reviews_count": 1089, "has_website": False, "categories": ["restaurant", "chinese"]},
    {"name": "The Burger Spot", "address": "159 W 72nd St, New York, NY 10023", "phone": "(212) 555-3579", "website": "", "rating": 4.0, "reviews_count": 678, "has_website": False, "categories": ["restaurant", "burgers"]},
    {"name": "Pho Saigon", "address": "264 Baxter St, New York, NY 10013", "phone": "(212) 555-4680", "website": "", "rating": 4.4, "reviews_count": 543, "has_website": False, "categories": ["restaurant", "vietnamese"]},
    {"name": "Rooftop Lounge", "address": "375 W 46th St, New York, NY 10036", "phone": "(212) 555-5791", "website": "https://rooftoplounge.nyc", "rating": 4.7, "reviews_count": 2345, "has_website": True, "categories": ["bar", "restaurant", "lounge"]},
    {"name": "Mediterranean Breeze", "address": "486 E 86th St, New York, NY 10028", "phone": "(212) 555-6802", "website": "", "rating": 4.5, "reviews_count": 876, "has_website": False, "categories": ["restaurant", "mediterranean"]},
    {"name": "The Deli Counter", "address": "597 2nd Ave, New York, NY 10016", "phone": "(212) 555-7913", "website": "", "rating": 4.2, "reviews_count": 312, "has_website": False, "categories": ["deli", "sandwiches"]},
    {"name": "Artisan Brew", "address": "608 Bleecker St, New York, NY 10014", "phone": "(212) 555-8024", "website": "https://artisanbrew.com", "rating": 4.6, "reviews_count": 1234, "has_website": True, "categories": ["bar", "brewery", "craft beer"]},
    {"name": "Thai Garden", "address": "719 9th Ave, New York, NY 10019", "phone": "(212) 555-9135", "website": "", "rating": 4.3, "reviews_count": 765, "has_website": False, "categories": ["restaurant", "thai"]},
    {"name": "French Quarter", "address": "820 E 61st St, New York, NY 10065", "phone": "(212) 555-0246", "website": "", "rating": 4.8, "reviews_count": 1890, "has_website": False, "categories": ["restaurant", "french", "fine dining"]},
]


def _make_demo_result(base: dict, query: str, location: str) -> dict:
    r = base.copy()
    r['latitude'] = round(40.7128 + random.uniform(-0.05, 0.05), 6)
    r['longitude'] = round(-74.0060 + random.uniform(-0.05, 0.05), 6)
    r['source'] = 'demo'
    return r


def scrape_google_maps(bot_id: int, config: Dict[str, Any], log_fn) -> List[Dict]:
    """
    Try real Google Maps API first. Falls back to demo data if no API key.
    Returns list of business dicts.
    """
    api_key = os.environ.get('GOOGLE_MAPS_API_KEY', '')
    query = config.get('query', 'restaurants')
    location = config.get('location', 'New York')
    max_results = min(int(config.get('max_results', 20)), 60)
    filter_no_website = config.get('filter_no_website', False)

    use_real_api = bool(api_key and api_key != 'your_google_maps_api_key_here')

    if use_real_api:
        log_fn(bot_id, "API_CALL", f"Using real Google Maps API — query: '{query}' in '{location}'")
        results = _real_scrape(api_key, query, location, max_results, log_fn, bot_id)
    else:
        log_fn(bot_id, "DEMO_MODE", f"No API key set — using demo data for '{query}' in '{location}'")
        results = _demo_scrape(query, location, max_results)

    if filter_no_website:
        before = len(results)
        results = [r for r in results if not r.get('has_website')]
        log_fn(bot_id, "FILTER_APPLIED", f"No-website filter: {before} → {len(results)} results")

    log_fn(bot_id, "BOT_COMPLETED", f"Returning {len(results)} businesses")
    return results


def _demo_scrape(query: str, location: str, max_results: int) -> List[Dict]:
    """Generate realistic demo results, seeded by query+location for consistency."""
    random.seed(hash(query + location) % (2**32))
    shuffled = DEMO_BUSINESSES[:]
    random.shuffle(shuffled)
    count = min(max_results, len(shuffled))
    return [_make_demo_result(b, query, location) for b in shuffled[:count]]


def _real_scrape(api_key: str, query: str, location: str, max_results: int, log_fn, bot_id: int) -> List[Dict]:
    """Call the real Google Maps Places API."""
    try:
        import googlemaps
        gmaps = googlemaps.Client(key=api_key)
        results = []

        places_result = gmaps.places(query=f"{query} in {location}", type='establishment')

        while len(results) < max_results:
            for place in places_result.get('results', []):
                try:
                    details = gmaps.place(place['place_id'])['result']
                    business = {
                        'name': details.get('name', ''),
                        'address': details.get('formatted_address', ''),
                        'phone': details.get('formatted_phone_number', ''),
                        'website': details.get('website', ''),
                        'rating': details.get('rating', 0),
                        'reviews_count': details.get('user_ratings_total', 0),
                        'latitude': details['geometry']['location']['lat'],
                        'longitude': details['geometry']['location']['lng'],
                        'place_id': details['place_id'],
                        'has_website': bool(details.get('website')),
                        'categories': details.get('types', []),
                        'source': 'google_maps_api',
                    }
                    results.append(business)
                    if len(results) >= max_results:
                        break
                    time.sleep(0.1)
                except Exception as e:
                    log_fn(bot_id, "PLACE_ERROR", str(e))
                    continue

            if len(results) >= max_results:
                break
            if 'next_page_token' in places_result:
                time.sleep(2)
                places_result = gmaps.places(
                    query=f"{query} in {location}",
                    page_token=places_result['next_page_token']
                )
            else:
                break

        return results

    except Exception as e:
        log_fn(bot_id, "API_ERROR", f"Google Maps API error: {e}. Falling back to demo data.")
        return _demo_scrape(query, location, max_results)
