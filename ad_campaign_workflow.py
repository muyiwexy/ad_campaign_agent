import asyncio
import json
from typing import Dict, Any, List
from agents import Runner
from csv_analyzer import summarize_csv, CSVSummary
from ad_platform_client import ads_client
from AI_agents import data_agent, creative_agent, optimizer_agent

async def run_ad_campaign_workflow(csv_path: str) -> Dict[str, Any]:
    """
    Complete workflow: Analyze → Generate → Optimize → Deploy
    """
    print("🚀 Starting Ad Campaign Agent Workflow\n")
    
    # -------------------------
    # STEP 1: Analyze CSV Data
    # -------------------------
    print("📊 Step 1: Analyzing campaign performance data...")
    csv_summary: CSVSummary = summarize_csv(csv_path)
    print(f"✓ Processed {csv_summary.rows} rows")
    print(f"✓ Campaign ID: {csv_summary.campaign_id}")
    print(f"✓ Avg CPC: ${csv_summary.avg_cpc:.2f}")
    print(f"✓ CTR: {csv_summary.ctr:.2%}")
    print(f"✓ Conv Rate: {csv_summary.conv_rate:.2%}")
    print(f"✓ top_performing_ads${csv_summary.top_performing_ads}")
    print(f"✓ Total Spend: ${csv_summary.total_spend:.2f}")
    print(f"✓ Total Conversions: {csv_summary.total_conversions}\n")
    
    # -------------------------
    # STEP 2: Generate Strategic Brief (Data Agent)
    # -------------------------
    print("🧠 Step 2: Generating strategic campaign brief...")
    
    brief_prompt = f"""Analyze this campaign performance data and provide strategic recommendations:

Campaign Summary:
- Total rows analyzed: {csv_summary.rows}
- Average CPC: ${csv_summary.avg_cpc:.2f}
- Average CTR: {csv_summary.ctr:.2%}
- Average Conversion Rate: {csv_summary.conv_rate:.2%}
- Total Spend: ${csv_summary.total_spend:.2f}
- Total Conversions: {csv_summary.total_conversions}
- Top Performing Ads: {', '.join(csv_summary.top_performing_ads)}

Provide a comprehensive brief with issues, opportunities, and recommendations."""

    # Run Data Agent with guardrails
    data_result = await Runner.run(data_agent, brief_prompt)
    brief_text = data_result.final_output
    
    print("✓ Strategic brief generated:")
    print(f"{brief_text[:500]}...\n")
    
    # -------------------------
    # STEP 3: Generate Creative Variations (Creative Agent)
    # -------------------------
    print("✍️  Step 3: Generating ad copy variations...")
    
    creative_prompt = f"""Campaign Brief:
{brief_text}

Landing Page: https://example.com/landing
Brand Voice: Friendly, benefit-driven, action-oriented
Target Audience: Budget-conscious shoppers looking for value

Generate 3 headline variants, 3 body text variants, and 2 CTA options.
Ensure all copy addresses the issues and opportunities identified in the brief."""

    creative_result = await Runner.run(creative_agent, creative_prompt)
    
    try:
        creative_json = creative_result.final_output_as(dict)
        if isinstance(creative_json, str):
            creative_json = json.loads(creative_json)
    except Exception:
        print("⚠️  Warning: Creative output not in JSON format, using raw text")
        creative_json = {"raw": creative_result.final_output}

    print(f"✓ Generated {len(creative_json.get('headlines', []))} headlines")
    print(f"✓ Generated {len(creative_json.get('bodies', []))} body variants")
    print(f"✓ Generated {len(creative_json.get('ctas', []))} CTAs")
    
    if 'headlines' in creative_json:
        print("\nSample Headlines:")
        for i, h in enumerate(creative_json['headlines'][:2], 1):
            print(f"  {i}. {h}")
    print()
    
    # -------------------------
    # STEP 4: Optimize and Select Best Variants (Optimizer Agent)
    # -------------------------
    print("💰 Step 4: Optimizing budget allocation and selecting top creatives...")
    
    optimizer_prompt = f"""Performance Metrics:
- Average CPC: ${csv_summary.avg_cpc:.2f}
- CTR: {csv_summary.ctr:.2%}
- Conversion Rate: {csv_summary.conv_rate:.2%}
- Total Budget Available: $5,000

Creative Variations:
{creative_json}

Campaign Brief Context:
{brief_text[:1000]}

Tasks:
1. Score each creative variant (headlines + bodies + CTAs)
2. Select top 2 combinations for A/B testing
3. Recommend budget split between variants
4. Suggest bid strategy for each variant
5. Define A/B test parameters (duration, traffic split, success criteria)"""

    optimizer_result = await Runner.run(optimizer_agent, optimizer_prompt)
    optimization_plan = optimizer_result.final_output
    
    print("✓ Optimization plan created:")
    
    # # -------------------------
    # # STEP 5: Deploy Ads to Platform
    # # -------------------------
    # print("🎯 Step 5: Deploying ads to platform...")
    
    # # Extract top 2 creative combinations from optimization plan
    # # In real implementation, parse optimization_plan to extract specific variants
    # creatives_to_deploy: List[Dict[str, Any]] = []
    
    # if isinstance(creative_json, dict) and 'headlines' in creative_json:
    #     # Deploy top 2 combinations
    #     for i in range(min(2, len(creative_json.get('headlines', [])))):
    #         creative = {
    #             "headline": creative_json['headlines'][i],
    #             "body": creative_json.get('bodies', [''])[i] if i < len(creative_json.get('bodies', [])) else '',
    #             "cta": creative_json.get('ctas', ['Learn More'])[0],
    #             "landing_url": "https://example.com/landing",
    #             "variant_name": f"Variant_{chr(65+i)}"  # A, B, C...
    #         }
    #         creatives_to_deploy.append(creative)
    
    # # Deploy to ad platform
    # deployed_ads = []
    # for creative in creatives_to_deploy:
    #     try:
    #         print(f"  → Deploying: {creative['variant_name']}")
    #         response = ads_client.create_ad(csv_summary.campaign_id, creative)
    #         deployed_ads.append(response)
    #         print(f"    ✓ Ad created: {response.get('ad_id', 'N/A')}")
    #     except Exception as e:
    #         print(f"    ✗ Deployment failed: {e}")
    #         print(f"      (This is expected if using placeholder API)")
    
    # print()
    
    # -------------------------
    # Return Complete Results
    # -------------------------
    return {
        "csv_summary": csv_summary.model_dump(),
        "strategic_brief": brief_text,
        "creative_variants": creative_json,
        "optimization_plan": optimization_plan,
        # "deployed_ads": deployed_ads,
        "status": "success"
    }

# -------------------------
# Main Entry Point
# -------------------------
if __name__ == "__main__":
    import sys
    
    # Accept CSV path as command line argument
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "ads_input.csv"
    
    print("="*60)
    print("OpenAI AgentKit: Ad Campaign Agent")
    print("="*60)
    print()
    
    # Run the workflow
    results = asyncio.run(run_ad_campaign_workflow(csv_path))
    
    # Print summary
    print("="*60)
    print("📈 WORKFLOW COMPLETE")
    print("="*60)
    print(f"Campaign ID: {results['csv_summary']['campaign_id']}")
    print(f"Rows Analyzed: {results['csv_summary']['rows']}")
    print(f"Creatives Generated: {len(results.get('creative_variants', {}).get('headlines', []))}")
    print(f"Status: {results['status']}")
    print(f"optimization_plan: {results['optimization_plan']}")
    print()