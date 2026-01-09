# Land SAT

This project automates the retrieval of raw **Landsat 8-9** satellite imagery from the USGS EarthExplorer database. 

It uses the **USGS Machine-to-Machine (M2M) API** to bypass manual downloading. It is designed to handle "Application Tokens" directly, making it robust against login timeouts and changing authentication protocols.

## Features
* **Direct API Access:** Connects directly to `m2m.cr.usgs.gov` (no browser needed).
* **Robust Coordinate Parsing:** Automatically detects and fixes deeply nested GeoJSON coordinates.
* **Smart Filtering:** Searches for images covering your specific Area of Interest (AOI) within a date range.
* **Raw Data Download:** Retrieves the full Product Bundle (`.tar`) containing all spectral bands (B1, B2, B3, etc.) required for scientific analysis.

## Prerequisites
* Python 3.x
* A USGS EROS Account (Register at [ers.cr.usgs.gov](https://ers.cr.usgs.gov/register))

## Installation

1.  **Clone or Download** this repository.
2.  **Install Dependencies** using the provided `requirements.txt`:
    ```bash
    pip install -r requirements.txt
    ```

## Configuration

Open the main script (e.g., `app3.py` or `usgs_download.py`) and update the **Configuration Section** at the top:

```python
USERNAME = "YOUR_USGS_USERNAME" 
APP_TOKEN = "YOUR_LONG_APPLICATION_TOKEN_HERE" 

GEOJSON_FILE = r"path/to/your/Sathirapuliyangulam_AOI.geojson"
OUTPUT_DIR = r"path/to/your/output_folder"
```

## How to Get Your APP_TOKEN
1. Login to your USGS Profile.
2. Go to Authentication Options (or "Application Tokens").
3. Click Create Application Token.
4. Copy the long generated string.
   * Note: If the token expires (usually after 1-4 hours), you must generate a new one and update the script.

## Usage
Run the script from your terminal:

```bash
python app3.py
```

## Expected Output
1. The script will verify your Token and exchange it for a Session Key.
2. It will read your `GeoJSON` file and calculate the bounding box.
3. It will search for Landsat 8-9 scenes from Jan 2025 to Jan 2026.
4. If found, it will download `.tar` files to your `OUTPUT_DIR`.

## Troubleshooting

| Error Message | Solution |
|---------------|----------|
| `API ERROR: Invalid API Key` | Your token has expired or was "logged out." Go to the USGS website, generate a NEW token, and paste it into the script. |
| `No images found` | 1. Check your GeoJSON coordinates (Lat/Lon might be swapped).<br>2. Widen the date range in the script (`acquisitionFilter`). |
| `Network Error` | Check your internet connection. The USGS API sometimes has downtime. |