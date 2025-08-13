import os
import requests
from bs4 import BeautifulSoup
import json
from dotenv import load_dotenv
from time import sleep

# Load API key from .env
load_dotenv()
OMDB_API_KEY = os.getenv("OMDB_API_KEY")

# IMDb Top Rated Movies page
IMDB_TOP_URL = "https://www.imdb.com/chart/top/"

def get_top_imdb_ids(limit=300):
    """
    Scrape IMDb top rated movies and return list of IMDb IDs.
    """
    print("Fetching IMDb Top Rated Movies list...")
    response = requests.get(IMDB_TOP_URL, headers={"Accept-Language": "en-US,en;q=0.5"})
    if response.status_code != 200:
        raise Exception(f"Failed to fetch IMDb page: {response.status_code}")

    soup = BeautifulSoup(response.text, "html.parser")
    rows = soup.select("table.chart tbody tr")

    imdb_ids = []
    for row in rows[:limit]:
        link = row.select_one("td.titleColumn a")
        if link and "/title/" in link["href"]:
            imdb_id = link["href"].split("/")[2]  # e.g., tt0111161
            imdb_ids.append(imdb_id)

    print(f"Found {len(imdb_ids)} IMDb IDs.")
    return imdb_ids


def fetch_movie_details(imdb_id):
    """
    Fetch movie details from OMDB API using IMDb ID.
    """
    url = f"http://www.omdbapi.com/?i={imdb_id}&apikey={OMDB_API_KEY}"
    response = requests.get(url)
    if response.status_code != 200:
        print(f"Failed to fetch {imdb_id}: {response.status_code}")
        return None
    return response.json()


def main():
    imdb_ids = get_top_imdb_ids(limit=300)

    movies_data = []
    for i, imdb_id in enumerate(imdb_ids, start=1):
        print(f"[{i}/{len(imdb_ids)}] Fetching data for {imdb_id}...")
        details = fetch_movie_details(imdb_id)
        if details and details.get("Response") == "True":
            movies_data.append(details)
        else:
            print(f"Skipping {imdb_id} due to missing data.")
        sleep(0.2)  # Prevent API rate limit issues

    # Save raw data
    os.makedirs("data/raw", exist_ok=True)
    raw_file_path = "data/raw/imdb_top300_raw.json"
    with open(raw_file_path, "w", encoding="utf-8") as f:
        json.dump(movies_data, f, indent=4, ensure_ascii=False)

    print(f"✅ Saved {len(movies_data)} movies to {raw_file_path}")


if __name__ == "__main__":
    main()
