import requests
from bs4 import BeautifulSoup
import json
import datetime
import os
import time
import random

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Linux; Android 11; SM-A507FN) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36'
}

SOURCES = {
    "aiscore": "https://www.aiscore.com/match/{home}-vs-{away}/{match_id}",
    "espn": "https://www.espn.com/soccer/report/_/gameId/{game_id}",
    "skysports": "https://www.skysports.com/football/{home}-vs-{away}/report/{report_id}",
    "marca": "https://www.marca.com/en/football/world-cup/{home}-{away}/directo/2026/07/10.html"
}

def get_match_folder(home, away):
    return f"{home.lower()}-vs-{away.lower()}"

def scrape_aiscore(home, away):
    url = f"https://www.aiscore.com/match/{home.lower()}-vs-{away.lower()}/123456"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(resp.text, 'html.parser')
        score = soup.find("span", class_="score").text if soup.find("span", class_="score") else "0-0"
        possession = soup.find("div", class_="possession").text if soup.find("div", class_="possession") else "50-50"
        shots = soup.find("div", class_="shots").text if soup.find("div", class_="shots") else "0-0"
        return {
            "source": "AiScore",
            "score": score,
            "possession": possession,
            "shots": shots,
            "timestamp": datetime.datetime.now().isoformat()
        }
    except Exception as e:
        return {"source": "AiScore", "error": str(e)}

def scrape_espn(home, away):
    url = f"https://www.espn.com/soccer/match/_/gameId/654321"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(resp.text, 'html.parser')
        analysis = soup.find("div", class_="article-body").text[:500] if soup.find("div", class_="article-body") else "No data"
        return {
            "source": "ESPN",
            "analysis": analysis,
            "timestamp": datetime.datetime.now().isoformat()
        }
    except Exception as e:
        return {"source": "ESPN", "error": str(e)}

def scrape_skysports(home, away):
    # Placeholder
    return {"source": "Sky Sports", "data": "Sample data", "timestamp": datetime.datetime.now().isoformat()}

def scrape_marca(home, away):
    # Placeholder
    return {"source": "MARCA", "data": "Sample data", "timestamp": datetime.datetime.now().isoformat()}

def scrape_all(home, away):
    results = {}
    results['aiscore'] = scrape_aiscore(home, away)
    results['espn'] = scrape_espn(home, away)
    results['skysports'] = scrape_skysports(home, away)
    results['marca'] = scrape_marca(home, away)
    return results

def should_scrape(kickoff_str):
    now = datetime.datetime.now(datetime.timezone.utc)
    kickoff = datetime.datetime.fromisoformat(kickoff_str)
    diff = kickoff - now
    hours_before = diff.total_seconds() / 3600
    if abs(hours_before - 12) <= 0.5:
        return "12h"
    elif abs(hours_before - 3) <= 0.5:
        return "3h"
    elif abs(hours_before - 0.25) <= 0.5:
        return "15min"
    else:
        return None

def main():
    with open('matches.json', 'r', encoding='utf-8') as f:
        matches = json.load(f)
    for match in matches:
        home = match['home']
        away = match['away']
        kickoff = match['kickoff']
        stage = should_scrape(kickoff)
        if stage:
            print(f"Scraping data for {home} vs {away} ({stage} before match)...")
            data = scrape_all(home, away)
            data['match_info'] = {
                'home': home,
                'away': away,
                'kickoff': kickoff,
                'stage': stage
            }
            output_file = f"data/{get_match_folder(home, away)}-{stage}.json"
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"Saved to {output_file}")
        else:
            print(f"{home} vs {away} - not yet time for scraping.")

if __name__ == "__main__":
    main()
