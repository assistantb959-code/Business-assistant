import os
import google.generativeai as genai
from openai import AsyncOpenAI
from database import get_tenant_db

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
openai_client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

async def generate_ai_reply(business_slug: str, user_message: str):
    business, conn_or_error = await get_tenant_db(business_slug)
    
    if not business:
        return {"error": conn_or_error}

    async with conn_or_error as conn:
        # 1. Fetch products for THIS business only
        products = await conn.fetch("SELECT name, price_rwf, image_url FROM products WHERE business_id = $1 AND stock > 0 LIMIT 5", business['id'])

    # 2. Build the prompt
    system_prompt = f"""
    You are {business['name']} Assistant. 
    You ONLY sell these products: {[dict(p) for p in products]}.
    You MUST NEVER mention other businesses.
    First message is always: "Hi! Can I help you to find products?"
    Reply in Kinyarwanda, English, French, or Swahili based on the user.
    """

    try:
        # Try Gemini First
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content(f"{system_prompt}\n\nCustomer: {user_message}")
        ai_text = response.text
    except Exception as e:
        # Fallback to OpenAI if Gemini fails
        response = await openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_message}]
        )
        ai_text = response.choices[0].message.content

    return {
        "ai_name": f"{business['name']} Assistant",
        "reply": ai_text,
        "cards": products # This sends the small image cards to the website widget
    }
