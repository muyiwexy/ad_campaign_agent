import os
import requests
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()

class AdsClient:
    """
    Client for ad platform API. Replace with actual provider:
    - Google Ads API: google-ads library
    - Meta Marketing API: facebook_business SDK
    - Your DSP's SDK
    """
    def __init__(self, base: str, api_key: str):
        self.base = base.rstrip("/")
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

    def create_ad(self, campaign_id: str, creative: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new ad creative"""
        url = f"{self.base}/campaigns/{campaign_id}/ads"
        resp = requests.post(url, json=creative, headers=self.headers)
        resp.raise_for_status()
        return resp.json()

    def update_ad(self, campaign_id: str, ad_id: str, patch: Dict[str, Any]) -> Dict[str, Any]:
        """Update existing ad"""
        url = f"{self.base}/campaigns/{campaign_id}/ads/{ad_id}"
        resp = requests.patch(url, json=patch, headers=self.headers)
        resp.raise_for_status()
        return resp.json()

    def fetch_performance(self, campaign_id: str, days: int = 14) -> Dict[str, Any]:
        """Fetch performance metrics"""
        url = f"{self.base}/campaigns/{campaign_id}/performance?days={days}"
        resp = requests.get(url, headers=self.headers)
        resp.raise_for_status()
        return resp.json()

# Initialize client
ads_client = AdsClient(
    os.getenv("ADS_API_BASE", "https://api.example-ads.com/v1"),
    os.getenv("ADS_API_KEY", "replace-me")
)