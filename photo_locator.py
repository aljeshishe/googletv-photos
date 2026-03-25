#!/usr/bin/env python3
"""
Photo Location Identifier
Downloads photos from URLs, identifies locations using AI vision,
geocodes them, and exports to CSV and KML.

Usage:
    python3 photo_locator.py urls.txt

Input:  text file with one photo URL per line
Output: <datetime>/results.csv and <datetime>/results.kml

Requires:
    uv sync

Environment:
    OPENROUTER_API_KEY in .env file (same directory or parent)
"""

import os
import sys
import csv
import time
import base64
import argparse
import requests
import concurrent.futures
from datetime import datetime
from pathlib import Path
from urllib.parse import quote
from dotenv import load_dotenv
from tqdm import tqdm

# --- Config ---
VISION_MODEL = "bytedance-seed/seed-2.0-mini"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
MAX_DOWNLOAD_WORKERS = 20
MAX_VISION_WORKERS = 10
NOMINATIM_DELAY = 1.1  # seconds between geocoding requests
DOWNLOAD_TIMEOUT = 15
VISION_TIMEOUT = 30
GEOCODE_TIMEOUT = 10


def load_api_key():
    """Load OpenRouter API key from .env file."""
    load_dotenv()
    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        # Try .env in script directory
        script_dir = Path(__file__).parent
        load_dotenv(script_dir / ".env")
        key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        print("Error: OPENROUTER_API_KEY not found in .env")
        sys.exit(1)
    return key


def load_urls(filepath):
    """Load URLs from a text file, one per line."""
    with open(filepath) as f:
        return [line.strip() for line in f if line.strip()]


def download_photo(args):
    """Download a single photo. Returns (index, url, image_bytes) or (index, url, None)."""
    idx, url = args
    suffixes = ["s0", "w1600", ""]
    for suffix in suffixes:
        try:
            test_url = url.rstrip("/") + "/" + suffix if suffix else url
            r = requests.get(test_url, timeout=DOWNLOAD_TIMEOUT)
            if r.status_code == 200 and len(r.content) > 1000:
                return (idx, url, r.content)
        except Exception:
            continue
    return (idx, url, None)


def download_all(urls):
    """Download all photos in parallel. Returns dict of {index: (url, bytes)}."""
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_DOWNLOAD_WORKERS) as ex:
        futures = {ex.submit(download_photo, (i, url)): i for i, url in enumerate(urls)}
        for future in tqdm(concurrent.futures.as_completed(futures), total=len(urls), desc="Downloading"):
            idx, url, data = future.result()
            if data:
                results[idx] = (url, data)

    print(f"Downloaded: {len(results)}/{len(urls)} ({len(urls) - len(results)} unavailable)")
    return results


def identify_location(api_key, image_bytes, model=VISION_MODEL):
    """Use AI vision to identify the location in a photo."""
    img_b64 = base64.b64encode(image_bytes).decode()

    try:
        r = requests.post(OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": model,
                "messages": [{
                    "role": "user",
                    "content": [
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}},
                        {"type": "text", "text": (
                            "Identify the specific location/place shown in this photo. "
                            "Reply with ONLY the place name in English, nothing else. "
                            "Be as specific as possible (landmark, city, country). "
                            "If you cannot identify the specific location, reply with exactly 'Unknown'.\n"
                            "Examples of good answers:\n"
                            "- Eiffel Tower, Paris, France\n"
                            "- Yosemite Valley, California, USA\n"
                            "- Kirkjufell, Snaefellsnes, Iceland"
                        )}
                    ]
                }],
                "max_tokens": 100
            },
            timeout=VISION_TIMEOUT
        )
        data = r.json()
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
        return content if content else "Unknown"
    except Exception as e:
        print(f"  Vision API error: {e}")
        return "Unknown"


def identify_all(api_key, photos, model=VISION_MODEL):
    """Identify locations for all photos in parallel. Returns dict of {index: location_name}."""
    results = {}
    items = sorted(photos.items())

    def _identify(item):
        idx, (_url, data) = item
        return idx, identify_location(api_key, data, model=model)

    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_VISION_WORKERS) as ex:
        futures = {ex.submit(_identify, item): item[0] for item in items}
        for future in tqdm(concurrent.futures.as_completed(futures), total=len(items), desc="Identifying"):
            idx, location = future.result()
            results[idx] = location

    identified = sum(1 for v in results.values() if v != "Unknown")
    print(f"Identified: {identified}/{len(photos)} ({len(photos) - identified} unknown)")
    return results


def geocode(place_name):
    """Geocode a place name to (lat, lon) using Nominatim."""
    if not place_name or place_name == "Unknown":
        return None, None

    # Try with full name first, then progressively simplify
    queries = [place_name]
    # Remove parenthetical info
    clean = place_name.split("(")[0].strip().rstrip(",")
    if clean != place_name:
        queries.append(clean)
    # Take last 2-3 parts (usually city, country)
    parts = [p.strip() for p in clean.split(",")]
    if len(parts) > 2:
        queries.append(", ".join(parts[-2:]))

    for query in queries:
        try:
            r = requests.get(NOMINATIM_URL,
                params={"q": query, "format": "json", "limit": 1},
                headers={"User-Agent": "PhotoLocationMapper/1.0"},
                timeout=GEOCODE_TIMEOUT)
            data = r.json()
            if data:
                return float(data[0]["lat"]), float(data[0]["lon"])
        except Exception:
            pass
        time.sleep(NOMINATIM_DELAY)

    return None, None


def geocode_all(locations):
    """Geocode all identified locations. Returns dict of {index: (lat, lon)}."""
    results = {}
    to_geocode = {k: v for k, v in locations.items() if v != "Unknown"}
    total = len(to_geocode)

    # Cache to avoid re-geocoding duplicate places
    cache = {}

    for idx, place in tqdm(sorted(to_geocode.items()), desc="Geocoding"):
        if place in cache:
            results[idx] = cache[place]
        else:
            lat, lon = geocode(place)
            if lat is not None:
                results[idx] = (lat, lon)
                cache[place] = (lat, lon)
            else:
                tqdm.write(f"  Failed to geocode: {place}")
            time.sleep(NOMINATIM_DELAY)

    print(f"Geocoded: {len(results)}/{total}")
    return results


def make_maps_link(place):
    """Create a Google Maps search link for a place name."""
    return f"https://www.google.com/maps/search/{quote(place)}"


def write_csv(filepath, urls, locations, coordinates):
    """Write results to CSV."""
    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["photo_url", "place_name", "latitude", "longitude", "google_maps_link"])

        for idx in sorted(set(list(locations.keys()))):
            url = urls[idx]
            place = locations.get(idx, "Unknown")
            lat, lon = coordinates.get(idx, (None, None))

            maps_link = ""
            if place != "Unknown":
                maps_link = make_maps_link(place)

            writer.writerow([
                url,
                place,
                lat if lat else "",
                lon if lon else "",
                maps_link
            ])

    total = len(locations)
    known = sum(1 for v in locations.values() if v != "Unknown")
    print(f"CSV saved: {filepath} ({total} rows, {known} identified)")


def write_kml(filepath, urls, locations, coordinates):
    """Write KML file with only known & geocoded locations."""
    placemarks = []
    for idx in sorted(coordinates.keys()):
        url = urls[idx]
        place = locations[idx]
        lat, lon = coordinates[idx]

        # Escape XML special chars in place name
        safe_place = place.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

        maps_link = make_maps_link(place)
        placemarks.append(f'''  <Placemark>
    <name>{safe_place}</name>
    <description><![CDATA[<a href="{url}s0">View Full Photo</a><br/><img src="{url}s400" width="400"/><br/><a href="{maps_link}">Google Maps</a>]]></description>
    <Point>
      <coordinates>{lon},{lat},0</coordinates>
    </Point>
  </Placemark>''')

    kml = f'''<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
<Document>
  <name>Photo Locations</name>
  <description>Auto-identified photo locations</description>
{"".join(chr(10) + p for p in placemarks)}
</Document>
</kml>'''

    with open(filepath, "w") as f:
        f.write(kml)

    print(f"KML saved: {filepath} ({len(placemarks)} placemarks)")


def main():
    parser = argparse.ArgumentParser(description="Identify locations in photos and export to CSV/KML")
    parser.add_argument("input", help="Text file with photo URLs (one per line)")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_dir = input_path.parent / datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir.mkdir(parents=True, exist_ok=True)

    api_key = load_api_key()

    # Step 1: Load URLs
    print(f"Loading URLs from {input_path}...")
    urls = load_urls(input_path)
    print(f"Found {len(urls)} URLs")

    # Step 2: Download photos
    print(f"\nDownloading photos...")
    photos = download_all(urls)

    if not photos:
        print("No photos downloaded. Exiting.")
        sys.exit(1)

    # Step 3: Identify locations
    print(f"\nIdentifying locations using {VISION_MODEL}...")
    locations = identify_all(api_key, photos)

    # Step 4: Geocode
    print(f"\nGeocoding locations...")
    coordinates = geocode_all(locations)

    # Step 5: Write outputs
    print(f"\nWriting outputs...")
    csv_path = output_dir / "results.csv"
    kml_path = output_dir / "results.kml"

    write_csv(csv_path, urls, locations, coordinates)
    write_kml(kml_path, urls, locations, coordinates)

    # Summary
    total = len(urls)
    downloaded = len(photos)
    identified = sum(1 for v in locations.values() if v != "Unknown")
    geocoded = len(coordinates)
    print(f"\n--- Summary ---")
    print(f"Total URLs:    {total}")
    print(f"Downloaded:    {downloaded}")
    print(f"Identified:    {identified}")
    print(f"Geocoded:      {geocoded}")
    print(f"Output:        {output_dir}/")


if __name__ == "__main__":
    main()
