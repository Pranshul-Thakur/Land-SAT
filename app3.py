import requests
import json
import os

USERNAME = "Pranshul_T" 
APP_TOKEN = "T9naO_YKdvdVYiSr!f17ALKsKtpZ4CPhmbObisN4eWc@sW7l_ze!ZVwpbT2ZhhgM"

GEOJSON_FILE = r"C:\Users\PC\Desktop\Ansh\data\Sathirapuliyangulam_AOI.geojson"
OUTPUT_DIR = r"C:\Users\PC\Desktop\Ansh\data\usgs_downloads"
DATASET_ALIAS = "landsat_ot_c2_l1" 
BASE_URL = "https://m2m.cr.usgs.gov/api/api/json/stable/"

def send_request(url_path, data, api_key=None):
    url = BASE_URL + url_path
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['X-Auth-Token'] = api_key
    
    try:
        response = requests.post(url, json=data, headers=headers)
        response_json = response.json()
    except Exception as e:
        print(f"Network Error: {e}")
        return None
    
    if response_json.get('errorCode'):
        msg = response_json.get('errorMessage') or response_json.get('errorMsg')
        print(f"API ERROR: {msg}")
        return None
        
    return response_json.get('data')

def get_bbox_padded(filename):
    with open(filename) as f:
        data = json.load(f)

    if 'features' in data:
        raw_coords = data['features'][0]['geometry']['coordinates']
    elif 'geometry' in data:
        raw_coords = data['geometry']['coordinates']
    else:
        raw_coords = data['coordinates']

    def flatten_coords(coords):
        if len(coords) == 2 and isinstance(coords[0], (int, float)):
            return [coords]
        
        flat_list = []
        for item in coords:
            if isinstance(item, list):
                flat_list.extend(flatten_coords(item))
        return flat_list

    all_points = flatten_coords(raw_coords)
    
    if not all_points:
        print("ERROR: Could not find any valid coordinates in GeoJSON.")
        exit()

    lons = [p[0] for p in all_points]
    lats = [p[1] for p in all_points]

    return {
        "lowerLeft": {"latitude": min(lats) - 0.1, "longitude": min(lons) - 0.1},
        "upperRight": {"latitude": max(lats) + 0.1, "longitude": max(lons) + 0.1}
    }

def main():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    print("Logging in...")
    payload = {"username": USERNAME, "token": APP_TOKEN}
    session_key = send_request("login-token", payload)
    
    if not session_key:
        print("CRITICAL: Login failed. Check your Token.")
        return

    print(f"Success! Session Key: {session_key[:5]}...")

    bbox = get_bbox_padded(GEOJSON_FILE)
    print("\n COORDINATES FOUND: ")
    print(f"Lat Range: {bbox['lowerLeft']['latitude']:.4f} to {bbox['upperRight']['latitude']:.4f}")
    print(f"Lon Range: {bbox['lowerLeft']['longitude']:.4f} to {bbox['upperRight']['longitude']:.4f}")

    search_payload = {
        "datasetName": DATASET_ALIAS,
        "maxResults": 5,
        "sceneFilter": {
            "spatialFilter": {
                "filterType": "mbr",
                "lowerLeft": bbox['lowerLeft'],
                "upperRight": bbox['upperRight']
            },
            "acquisitionFilter": {
                "start": "2025-01-01", 
                "end": "2026-01-08"
            }
        }
    }

    print("Searching for scenes...")
    results = send_request("scene-search", search_payload, session_key)
    
    if not results or not results.get('results'):
        print("\nRESULT: No images found.")
        return

    scenes = results['results']
    print(f"\nSUCCESS! Found {len(scenes)} scenes.")

    for scene in scenes:
        entity_id = scene['entityId']
        display_id = scene['displayId']
        print(f"\nProcessing: {display_id}")

        dl_options = send_request("download-options", 
                                  {"datasetName": DATASET_ALIAS, "entityIds": [entity_id]}, 
                                  session_key)
        
        product_id = None
        if dl_options:
            for p in dl_options:
                if p['available'] and "Bundle" in p['productName']:
                    product_id = p['id']
                    break
            if not product_id and dl_options:
                 product_id = dl_options[0]['id']

        if not product_id:
            print("No downloadable product found.")
            continue

        dl_request = send_request("download-request", 
                                  {"downloads": [{"entityId": entity_id, "productId": product_id}]}, 
                                  session_key)
        
        if dl_request and len(dl_request['availableDownloads']) > 0:
            url = dl_request['availableDownloads'][0]['url']
            print(f"Downloading file...")
            filename = os.path.join(OUTPUT_DIR, f"{display_id}.tar")
            
            with requests.get(url, stream=True) as r:
                r.raise_for_status()
                with open(filename, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=8192): 
                        f.write(chunk)
            print("Download Complete.")
        else:
            print("Download link request failed.")

    send_request("logout", None, session_key)
    print("\nDone.")

if __name__ == "__main__":
    main()