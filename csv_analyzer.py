import math
import pandas as pd
from pydantic import BaseModel
from typing import List

class CSVSummary(BaseModel):
    campaign_id: str
    rows: int
    avg_cpc: float | None
    ctr: float | None
    conv_rate: float | None
    top_performing_ads: List[str]
    total_spend: float
    total_conversions: int

def summarize_csv(path: str) -> CSVSummary:
    """Analyze CSV and extract key performance metrics"""
    df = pd.read_csv(path)
    rows = len(df)
    
    # Calculate metrics
    df["ctr"] = df.apply(
        lambda r: (r.clicks / r.impressions) 
        if r.impressions and not math.isnan(r.impressions) 
        else 0.0, 
        axis=1
    )
    df["cpc"] = df.apply(
        lambda r: (r.spend / r.clicks) 
        if r.clicks and not math.isnan(r.clicks) 
        else float("nan"), 
        axis=1
    )
    df["conv_rate"] = df.apply(
        lambda r: (r.conversions / r.clicks) 
        if r.clicks and not math.isnan(r.clicks) 
        else 0.0, 
        axis=1
    )
    
    # Extract summary stats
    campaign_id = df["campaign_id"].iloc[0] if rows > 0 else "unknown"
    avg_cpc = float(df["cpc"].mean(skipna=True)) if "cpc" in df.columns else None
    ctr = float(df["ctr"].mean()) if "ctr" in df.columns else None
    conv_rate = float(df["conv_rate"].mean()) if "conv_rate" in df.columns else None
    
    # Identify top performers
    top_ads = df.sort_values("conversions", ascending=False).head(5)["ad_id"].astype(str).tolist()
    
    return CSVSummary(
        campaign_id=campaign_id,
        rows=rows,
        avg_cpc=avg_cpc,
        ctr=ctr,
        conv_rate=conv_rate,
        top_performing_ads=top_ads,
        total_spend=float(df["spend"].sum()),
        total_conversions=int(df["conversions"].sum())
    )