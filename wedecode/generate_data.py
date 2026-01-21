import os
import json
import time
from dotenv import load_dotenv
from google import genai


load_dotenv()


client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
model = client.models.get(model="gemini-3-flash-preview")


def generate_company_data(count: int = 1):
    prompt = f"""
    Generate EXACTLY {count} realistic startup companies.
   
    Each company MUST include:
    - name
    - tagline (max 100 chars)
    - description (2-3 paragraphs)
    - industry (FinTech, HealthTech, EdTech, E-commerce, SaaS)
    - founded_year (2020-2025)
    - employee_count (10-250)
    - headquarters (city, country)
    - website_url
    - products (3-4 products each)
   
    Each product MUST include:
    - name, description, target_audience
    - key_features (bullet points as string)
    - pricing_model (Free, Freemium, Subscription, Enterprise)
   
    Output ONLY valid JSON array.
    """
   
    response = model.generate_content(prompt)
    return json.loads(response.text.strip())


def main():
    print(" Generating 10 companies with gemini-3-flash-preview...")
    all_companies = []
   
    for i in range(10):
        print(f"Company {i+1}/10...", end=" ")
        try:
            companies = generate_company_data(1)
            all_companies.extend(companies)
            time.sleep(1)
            print("✅")
        except Exception as e:
            print(f"❌ {str(e)[:50]}...")
            time.sleep(2)
            continue
   
    # Fix json.dump syntax error
    output = {"companies": all_companies[:10]}
    with open("startup_data.json", "w") as f:
        json.dump(output, f, indent=2)
   
    print(f"Generated {len(all_companies)} companies")
    print("startup_data.json created!")
    print("------------------------------1.COMPLETED!-----------------------------------------")


if __name__ == "__main__":
    main()