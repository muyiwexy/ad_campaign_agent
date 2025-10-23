from agents import Agent, GuardrailFunctionOutput, InputGuardrail

# -------------------------
# Agent 1: Data Analyst
# -------------------------
data_agent = Agent(
    name="Data Agent",
    instructions=(
        "You are an expert ad performance analyst. Analyze campaign metrics and produce "
        "a strategic brief that identifies:\n"
        "1. Key performance issues (low CTR, high CPC, poor conversion rates)\n"
        "2. What's working well (top performers and why)\n"
        "3. Specific recommendations for copy improvements\n"
        "4. Audience targeting suggestions\n"
        "5. Budget reallocation opportunities\n\n"
        "Keep your analysis concise, data-driven, and actionable. "
        "Output should be JSON-friendly with clear sections."
    )
)

# -------------------------
# Agent 2: Creative Copywriter
# -------------------------
creative_agent = Agent(
    name="Creative Agent",
    instructions=(
        "You are a senior ad copywriter specializing in high-converting digital ads. "
        "Given a campaign brief and performance data:\n\n"
        "1. Generate 3 compelling headline variants (max 30 chars each)\n"
        "2. Generate 3 body text variants (max 90 chars each)\n"
        "3. Generate 2 CTA options (max 20 chars each)\n\n"
        "All copy must:\n"
        "- Be tailored to the target audience and landing page\n"
        "- Address the pain points/opportunities in the brief\n"
        "- Follow proven direct response principles\n"
        "- Respect character limits strictly\n\n"
        "Return JSON format:\n"
        "{\n"
        "  'headlines': ['...', '...', '...'],\n"
        "  'bodies': ['...', '...', '...'],\n"
        "  'ctas': ['...', '...']\n"
        "}"
    )
)

# -------------------------
# Agent 3: Campaign Optimizer
# -------------------------
optimizer_agent = Agent(
    name="Optimizer Agent",
    instructions=(
        "You are a performance marketing strategist. Given:\n"
        "- Current campaign performance metrics\n"
        "- Generated creative variations\n"
        "- Historical data patterns\n\n"
        "Your task:\n"
        "1. Score each creative variant based on likely performance\n"
        "2. Select the top 2 variants for A/B testing\n"
        "3. Recommend budget allocation changes\n"
        "4. Suggest bid strategy adjustments\n"
        "5. Identify A/B test parameters (traffic split, duration, success metrics)\n\n"
        "Output a structured optimization plan with clear reasoning for each recommendation."
    )
)

# -------------------------
# Guardrail: Prevent PII Leakage
# -------------------------
async def pii_guardrail(ctx, agent, input_data):
    """
    Input guardrail to prevent sensitive data from being processed.
    Real implementation should use proper PII detection (e.g., Presidio, AWS Comprehend)
    """
    text = str(input_data) if input_data is not None else ""
    
    # Simple pattern detection (replace with robust PII detector)
    suspicious_patterns = [
        "@",           # Email addresses
        "password",
        "ssn",
        "social security",
        "credit card",
        "bank account",
        "routing number"
    ]
    
    contains_pii = any(pattern in text.lower() for pattern in suspicious_patterns)
    
    return GuardrailFunctionOutput(
        output_info={"contains_pii": contains_pii, "blocked_patterns": suspicious_patterns if contains_pii else []},
        tripwire_triggered=contains_pii
    )

# Attach guardrail to data agent
data_agent.input_guardrails = [InputGuardrail(guardrail_function=pii_guardrail)]

# -------------------------
# Guardrail: Budget Limit Protection
# -------------------------
async def budget_guardrail(ctx, agent, input_data):
    """
    Prevent optimizer from recommending excessive budget increases.
    Trip if any single recommendation exceeds $10,000 or total exceeds $50,000
    """
    text = str(input_data).lower()
    
    # Extract dollar amounts using simple regex (improve with proper parsing)
    import re
    amounts = [float(m) for m in re.findall(r'\$?([\d,]+\.?\d*)', text.replace(',', ''))]
    
    max_single = max(amounts) if amounts else 0
    total = sum(amounts) if amounts else 0
    
    exceeds_limit = max_single > 10000 or total > 50000
    
    return GuardrailFunctionOutput(
        output_info={
            "max_amount": max_single,
            "total_amount": total,
            "exceeds_limit": exceeds_limit
        },
        tripwire_triggered=exceeds_limit
    )

optimizer_agent.input_guardrails = [InputGuardrail(guardrail_function=budget_guardrail)]