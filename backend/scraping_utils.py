# backend/scraping_utils.py
import requests
from bs4 import BeautifulSoup

def scrape_ewg_for_info(name: str):
    try:
        # Search query on EWG Skin Deep database
        search_url = f"https://www.ewg.org/skindeep/search/?search={name}"
        res = requests.get(search_url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        if res.status_code != 200:
            return {"summary": "EWG site not reachable"}

        soup = BeautifulSoup(res.text, "html.parser")

        # Find first product/ingredient link
        link = soup.find("a", class_="product-name")
        if not link or not link.get("href"):
            return {"summary": "No EWG data found"}

        ingredient_url = "https://www.ewg.org" + link.get("href")
        ingredient_res = requests.get(ingredient_url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        ing_soup = BeautifulSoup(ingredient_res.text, "html.parser")

        # Extract summary / description
        summary_tag = ing_soup.find("div", class_="substance-info")
        if summary_tag:
            return {"summary": summary_tag.get_text(strip=True)}

        return {"summary": "No summary available"}
    except Exception as e:
        return {"summary": f"Error fetching EWG: {str(e)}"}
