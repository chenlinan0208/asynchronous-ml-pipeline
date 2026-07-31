import time
import requests

# 💡 Your working 20-character Finnhub developer key token
FINNHUB_TOKEN = "d93e81hr01qgqnuacgkg"

INGEST_URL = "http://localhost:8000/news/ingest"

# 💡 The exact fixed URL with the full API folder pathways restored
NEWS_API_URL = f"https://finnhub.io/api/v1/company-news?symbol=AAPL&from=2024-01-01&to=2024-12-31&token={FINNHUB_TOKEN}"

# Production gateway header to match browser layouts
HTTP_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def run_real_world_market_stream():
    print("🚀 Connecting Live Financial News Network Streaming Faucet...")
    print("Fetching live global headlines via Finnhub Developer Pipeline API...\n" + "="*70)
    
    processed_headlines = set()
    
    while True:
        try:
            # Send the request with browser-identity headers and block automated redirects
            api_response = requests.get(NEWS_API_URL, headers=HTTP_HEADERS, allow_redirects=False, timeout=5.0)
            
            if api_response.status_code == 200:
                live_articles = api_response.json()
                
                for article in live_articles[:5]:
                    headline_text = article.get("headline", "")
                    related_ticker = article.get("related", "")
                    
                    if not related_ticker or len(related_ticker) > 5:
                        related_ticker = "SPY"
                    
                    if headline_text and headline_text not in processed_headlines:
                        processed_headlines.add(headline_text)
                        
                        payload = {"ticker": related_ticker, "headline": headline_text}
                        backend_response = requests.post(INGEST_URL, params=payload, timeout=2.0)
                        
                        if backend_response.status_code == 200:
                            print(f"✅ Ingested Live Stream -> [{payload['ticker']}]: '{payload['headline'][:50]}...'")
                        
            elif api_response.status_code in [301, 302]:
                print("⚠️ Network Block: Finnhub security shield redirected the request. Tweaking connection protocol...")
                time.sleep(10)
                
            elif api_response.status_code == 429:
                print("⚠️ Rate Limit Triggered. Cooling down...")
                time.sleep(30)
                
        except Exception as e:
            print(f"❌ Pipeline Ingestion Drop Warning: {str(e)}")
            
        time.sleep(10.0)

if __name__ == "__main__":
    run_real_world_market_stream()
