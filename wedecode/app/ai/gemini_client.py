import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def generate_startup_data(count: int = 2):
    prompt = f"""
    Generate {count} realistic startup companies in JSON format.

    Each company must include:
    - name
    - tagline (max 100 characters)
    - description (2 paragraphs)
    - industry (FinTech, HealthTech, EdTech, E-commerce, SaaS)
    - founded_year
    - employee_count
    - headquarters (city, country)
    - website_url
    - products (list)

    Each product must include:
    - name
    - description
    - target_audience
    - key_features (bullet points as a single string)
    - pricing_model (Free, Freemium, Subscription, Enterprise)

    Output ONLY valid JSON.
    No markdown.
    No explanation.
    """

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt
    )

    # response.text can be None in rare cases, so strip safely
    return json.loads(response.text.strip())
