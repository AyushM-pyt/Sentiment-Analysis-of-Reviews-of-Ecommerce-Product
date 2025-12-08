from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json
import random

def setup_browser(headless=False):
    """Setup Chrome with better stealth + quiet logs"""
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
    options.add_argument('--log-level=3')  # ✅ Suppress noisy Chrome logs (GCM, TensorFlow, etc.)
    
    try:
        driver = webdriver.Chrome(options=options)
    except:
        print("❌ ChromeDriver missing! Download: https://googlechromelabs.github.io/chrome-for-testing/")
        raise
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver

def extract_reviews_from_page(driver, max_reviews=50):
    """Extract reviews from current page - with better filtering"""
    reviews = []
    try:
        # Wait for reviews to load
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.lvJbLV.col-12-12"))
        )
        print("✓ Reviews visible!")
        
        # Find all potential blocks
        review_blocks = driver.find_elements(By.CSS_SELECTOR, "div.lvJbLV.col-12-12")
        print(f"Found {len(review_blocks)} blocks on page")
        
        for block in review_blocks:
            if len(reviews) >= max_reviews:
                break
            try:
                # ✅ Quick filter: Skip if no title (non-review block like ads)
                if not block.find_elements(By.CSS_SELECTOR, "p.qW2QI1"):
                    continue
                
                # Now extract (rating should exist if title does)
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

def scrape_flipkart_reviews(url, max_reviews=100):
    driver = setup_browser(headless=False)  # Visible first
    all_reviews = []
    base_url = url.split('&page=')[0] if '&page=' in url else url  # Clean base
    page_num = 30
    seen_reviews = set()  # Dedupe by (title + date)
    
    try:
        while len(all_reviews) < max_reviews:
            current_url = f"{base_url}&page={page_num}"
            print(f"\n🔄 Loading page {page_num}... URL: {current_url}")
            driver.get(current_url)
            time.sleep(random.uniform(3, 6))  # Human-like delay
            
            page_reviews = extract_reviews_from_page(driver, max_reviews - len(all_reviews))
            
            # Filter & dedupe
            valid_new = []
            for rev in page_reviews:
                key = (rev['title'], rev['date'])
                if key not in seen_reviews:
                    seen_reviews.add(key)
                    valid_new.append(rev)
            
            all_reviews.extend(valid_new)
            print(f"Added {len(valid_new)} new reviews (total: {len(all_reviews)})")
            
            if len(valid_new) == 0:
                print("No new reviews—stopping")
                break
            
            # Pagination: Manual URL build (avoids loop bug)
            page_num += 1
            if page_num > 150:  # Safety
                break
        
    except Exception as e:
        print(f"🚨 Error: {e}")
    finally:
        driver.quit()
    
    return all_reviews
import os  # Add this at the top if not already there

# MAIN - Now appends/merges with dedupe
if __name__ == "__main__":
    flipkart_url = "https://www.flipkart.com/samsung-galaxy-s24-fe-5g-mint-128-gb/product-reviews/itme960199e26f23?pid=MOBH4ZG3TSXHKXH2&lid=LSTMOBH4ZG3TSXHKXH2BH0BQS&marketplace=FLIPKART&page=1"

    print("🚀 Scraping Flipkart reviews...")
    new_reviews = scrape_flipkart_reviews(flipkart_url, max_reviews=200)  # Fresh batch
    
    filename = "reviews.json"
    
    # Load existing
    existing_reviews = []
    if os.path.exists(filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                existing_reviews = json.load(f)
            print(f"Loaded {len(existing_reviews)} existing reviews")
        except json.JSONDecodeError:
            print("⚠️ Existing JSON corrupted—starting fresh")
            existing_reviews = []
    else:
        print("No existing file—starting fresh")
    
    # Merge: Dedupe by (title, date)
    seen = {(r['title'], r['date']) for r in existing_reviews}
    merged_reviews = existing_reviews[:]
    added_count = 0
    for rev in new_reviews:
        key = (rev['title'], rev['date'])
        if key not in seen:
            seen.add(key)
            merged_reviews.append(rev)
            added_count += 1
    
    # Save merged
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(merged_reviews, f, indent=2, ensure_ascii=False)
    
    print(f"\n🎉 Added {added_count} new unique reviews. Total: {len(merged_reviews)} saved to {filename}")
    
    if merged_reviews:
        # Preview last added (or first if none new)
        preview_rev = merged_reviews[-1] if added_count > 0 else merged_reviews[0]
        print(f"\n📝 Latest Example:")
        print(f"Reviewer: {preview_rev['reviewer']}")
        print(f"Rating: {preview_rev['rating']}")
        print(f"Title: {preview_rev['title']}")
        print(f"Text: {preview_rev['review_text'][:100]}...")
        print(f"Date: {preview_rev['date']}")
        print(f"Verified: {preview_rev['verified_purchase']}")
        print(f"Helpful: {preview_rev['helpful_votes']}")
    else:
        print("\nNo new reviews added—dataset unchanged!")