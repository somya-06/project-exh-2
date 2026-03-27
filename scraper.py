import requests
from bs4 import BeautifulSoup
import time
import random
import re

def get_review_page_url(url):
    """
    Converts a standard product link into the dedicated 'All Reviews' page.
    This is necessary because standard pages don't allow page jumping (?page=2).
    """
    # 1. Amazon India/Global Converter
    if 'amazon' in url.lower():
        match = re.search(r"/(dp|product|gp/product)/([a-zA-Z0-9]{10})", url)
        if match:
            asin = match.group(2)
            domain_match = re.search(r"amazon\.([a-z\.]{2,6})", url)
            domain = domain_match.group(1) if domain_match else "in"
            return f"https://www.amazon.{domain}/product-reviews/{asin}/ref=cm_cr_dp_d_show_all_btm?reviewerType=all_reviews"
    
    # 2. Flipkart Converter
    elif 'flipkart' in url.lower():
        if '/p/' in url:
            return url.replace('/p/', '/product-reviews/')
            
    return url

def scrape_product_reviews(base_url):
    """
    Scrapes up to 50 reviews by navigating through 5 pages of the product site.
    """
    # A list of real-world browser 'disguises'
    user_agents = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Edge/122.0.2365.66',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
    ]
    
    # Convert the URL to the correct format
    review_url = get_review_page_url(base_url)
    all_reviews = []
    
    # Session helps maintain cookies, making the scraper look more human
    session = requests.Session()
    
    # Loop through 5 pages to get ~50 reviews
    for page in range(1, 6):
        # Determine pagination syntax based on the site
        if 'amazon' in review_url.lower():
            paginated_url = f"{review_url}&pageNumber={page}"
        else:
            paginated_url = f"{review_url}?page={page}"
            
        # Select a random user-agent for this specific request
        headers = {
            'User-Agent': random.choice(user_agents),
            'Accept-Language': 'en-US, en;q=0.5',
            'Referer': 'https://www.google.com/'
        }
        
        try:
            response = session.get(paginated_url, headers=headers, timeout=15)
            
            # If we get a 403 or 503 error, we've been temporarily blocked
            if response.status_code != 200:
                print(f"Blocked on page {page} with status {response.status_code}")
                break
                
            soup = BeautifulSoup(response.text, 'html.parser')
            page_reviews = []
            
            # Extract logic for Flipkart
            if 'flipkart' in review_url.lower():
                elements = soup.find_all('div', class_='t-ZTKy')
                for el in elements:
                    text = el.get_text(strip=True).replace('READ MORE', '')
                    if len(text) > 20: 
                        page_reviews.append(text)
            
            # Extract logic for Amazon
            elif 'amazon' in review_url.lower():
                elements = soup.find_all('span', {'data-hook': 'review-body'})
                for el in elements:
                    text = el.get_text(strip=True)
                    if len(text) > 20: 
                        page_reviews.append(text)
            
            # Stop if the page is empty
            if not page_reviews:
                break
                
            all_reviews.extend(page_reviews)
            
            # Anti-bot delay: Wait 1-3 seconds before hitting the next page
            time.sleep(random.uniform(1, 3))
            
        except Exception as e:
            print(f"Error on page {page}: {e}")
            break
            
    # Remove duplicates and return a clean list
    final_list = list(dict.fromkeys(all_reviews))
    return final_list[:50]