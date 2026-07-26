from app.services.llm_service import LLMService

llm = LLMService()

def generate_email(business):
    """
    Generates a personalized cold outreach email for a given Business SQLAlchemy model object.
    Returns dict containing 'subject' and 'body'.
    """
    result = llm.generate_outreach_email(
        business_name=business.name,
        category=business.category or "",
        summary=business.website_summary or business.business_description or "",
        services=business.services or "",
        usp=business.usp or ""
    )
    return result