"""
Fixed Flipkart Review Scraper - Matches Dec 2025 HTML Structure
Grabs name, rating, title, text, date from your Samsung S24 FE page
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json
import random

def setup_browser(headless=False):
    """Setup Chrome with better stealth"""
    options = Options()
    if headless:
        options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    # Rotate user-agents
    ua = random.choice([
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    ])
    options.add_argument(f'--user-agent={ua}')
    
    try:
        driver = webdriver.Chrome(options=options)
    except:
        print("❌ ChromeDriver missing! Download: https://googlechromelabs.github.io/chrome-for-testing/")
        raise
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver

def extract_reviews_from_page(driver, max_reviews=50):
    """Extract reviews from current page"""
    reviews = []
    try:
        # Wait for reviews to load
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.lvJbLV.col-12-12"))
        )
        print("✓ Reviews visible!")
        
        # Find all review blocks on this page
        review_blocks = driver.find_elements(By.CSS_SELECTOR, "div.lvJbLV.col-12-12")
        print(f"Found {len(review_blocks)} blocks on page")
        
        for block in review_blocks:
            if len(reviews) >= max_reviews:
                break
            try:
                # Updated selectors from your HTML
                rating_elem = block.find_element(By.CSS_SELECTOR, "div.MKiFS6.ojKpP6")
                rating = rating_elem.text.strip() + " out of 5"
                
                title_elem = block.find_element(By.CSS_SELECTOR, "p.qW2QI1")
                title = title_elem.text.strip()
                
                text_elem = block.find_element(By.CSS_SELECTOR, "div.G4PxIA > div > div")
                text_parts = [span.text.strip() for span in text_elem.find_elements(By.TAG_NAME, "span")]
                text = ' '.join(text_parts) if text_parts else text_elem.text.strip()
                if not text:
                    text = "N/A"
                
                reviewer_elem = block.find_element(By.CSS_SELECTOR, "p.zJ1ZGa.ZDi3w2")
                reviewer = reviewer_elem.text.strip()
                
                # Date: Last p.zJ1ZGa in the reviewer row
                date_elems = block.find_elements(By.CSS_SELECTOR, ".row.f6dnIR p.zJ1ZGa")
                date = date_elems[-1].text.strip() if date_elems else "N/A"
                
                # Verified: Check for checkmark SVG
                verified = bool(block.find_elements(By.CSS_SELECTOR, "svg.m0AJbz"))
                
                # Helpful votes: First .Fp3hrV
                helpful_elems = block.find_elements(By.CSS_SELECTOR, ".xjaGkY .Fp3hrV")
                helpful = helpful_elems[0].text.strip() if helpful_elems else "0"
                
                reviews.append({
                    "reviewer": reviewer,
                    "rating": rating,
                    "title": title,
                    "review_text": text,
                    "date": date,
                    "verified_purchase": verified,
                    "helpful_votes": helpful,
                    "platform": "Flipkart"
                })
            except Exception as e:
                print(f"⚠️ Skip block: {e}")
                continue
        
        print(f"Extracted {len(reviews)} reviews from this page")
        return reviews
    
    except Exception as e:
        print(f"❌ Extraction error: {e}")
        return []

def scrape_flipkart_reviews(url, max_reviews=50):
    driver = setup_browser(headless=False)  # Visible first—set True after testing
    all_reviews = []
    current_url = url
    page_num = 1
    
    try:
        while len(all_reviews) < max_reviews:
            print(f"\n🔄 Loading page {page_num}...")
            driver.get(current_url)
            time.sleep(random.uniform(3, 6))  # Random delay to mimic human
            
            page_reviews = extract_reviews_from_page(driver, max_reviews - len(all_reviews))
            all_reviews.extend(page_reviews)
            
            if len(page_reviews) == 0:
                print("No more reviews—stopping")
                break
            
            # Find Next button
            try:
                next_link = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "a.jgg0SZ"))
                )
                if "disabled" in next_link.get_attribute("class") or not next_link.is_enabled():
                    print("No next page")
                    break
                current_url = next_link.get_attribute("href")
                print(f"Next page URL: {current_url}")
                page_num += 1
            except:
                print("No next button—end of reviews")
                break
        
        if not all_reviews:
            print("❌ 0 reviews! Saving current page for debug...")
            with open("debug_page.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            # Quick JSON dump of page title/elements for check
            debug = {"title": driver.title, "review_count_attempted": len(all_reviews)}
            with open("debug_reviews.json", "w") as f:
                json.dump(debug, f, indent=2)
    
    except Exception as e:
        print(f"🚨 Scrape error: {e}")
    finally:
        driver.quit()
    
    return all_reviews

# MAIN - Your URL (works perfectly)
if __name__ == "__main__":
    flipkart_url = "https://www.flipkart.com/samsung-galaxy-s24-fe-5g-mint-128-gb/product-reviews/itme960199e26f23?pid=MOBH4ZG3TSXHKXH2&lid=LSTMOBH4ZG3TSXHKXH2BH0BQS&marketplace=FLIPKART"
    
    print("🚀 Scraping Flipkart reviews...")
    reviews = scrape_flipkart_reviews(flipkart_url, max_reviews=50)
    
    # Save full JSON
    filename = "reviews.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(reviews, f, indent=2, ensure_ascii=False)
    
    print(f"\n🎉 Success! Saved {len(reviews)} reviews to {filename}")
    
    if reviews:
        # Preview first review
        first = reviews[0]
        print(f"\n📝 Example:")
        print(f"Reviewer: {first['reviewer']}")
        print(f"Rating: {first['rating']}")
        print(f"Title: {first['title']}")
        print(f"Text: {first['review_text'][:100]}...")
        print(f"Date: {first['date']}")
        print(f"Verified: {first['verified_purchase']}")
        print(f"Helpful: {first['helpful_votes']}")
    else:
        print("\n💡 Still 0? Check debug_page.html (open in browser, F12 > Elements > Search 'lvJbLV')")
        print("Or try: VPN, slower connection, or update ChromeDriver.")