# simulator.py
import time
import random
import requests

API_URL = "http://localhost:8000/news/ingest"

# A comprehensive array of real-world mock market headline streams
MOCK_FEED = [
    {"ticker": "AAPL", "headline": "Apple announces groundbreaking micro-LED displays for next-gen consumer devices."},
    {"ticker": "TSLA", "headline": "Tesla vehicle deliveries drop 8% over quarterly estimates due to supply chain constraints."},
    {"ticker": "NVDA", "headline": "NVIDIA unveils custom enterprise-grade Blackwell architecture AI infrastructure cluster."},
    {"ticker": "MSFT", "headline": "Microsoft integrates advanced semantic reasoning agents into core enterprise cloud suites."},
    {"ticker": "AMZN", "headline": "Amazon fulfillment operations compromised following localized data center system blackout."},
    {"ticker": "GOOGL", "headline": "Alphabet faces structural antitrust pressures from regulatory commissions regarding ad-tech operations."},
    {"ticker": "NFLX", "headline": "Netflix global subscriber metrics spike past record high following viral live-stream broadcast event."}
]

def run_live_market_simulator():
    print("🚀 Initializing Real-Time Financial Ingestion Stream Simulator...")
    print("Press Ctrl+C to terminate the streaming simulation feed.\n" + "="*60)
    
    stream_count = 0
    while True:
        # Randomly select a financial market event payload
        payload = random.choice(MOCK_FEED)
        stream_count += 1
        
        try:
            # Inject data into your running FastAPI system via HTTP POST request
            response = requests.post(API_URL, params=payload)
            
            if response.status_code == 200:
                print(f"[STREAM #{stream_count}] Successfully ingested event -> {payload['ticker']}: '{payload['headline'][:40]}...' | Status: Queued")
            else:
                print(f"❌ Ingestion pipeline rejected streaming event: Status {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Connection Error: Is your Uvicorn Web Server running on port 8000?")
            break
            
        # Wait a random duration between 1 to 4 seconds before spitting out the next headline
        time.sleep(random.uniform(1.0, 4.0))

if __name__ == "__main__":
    run_live_market_simulator()
