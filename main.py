"""
Week 1 Assignment: FastAPI Server — AI-Powered Motivational Quotes
Uses Groq API (free tier) to generate personalized motivational quotes.
"""
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
import os
import random
from groq import Groq

app = FastAPI(
    title="🚀 AI Motivational Quote Server",
    description="Week 1 Assignment — AI Engineering Fast Track 2026",
    version="1.0.0"
)

# Initialize Groq client (free, fast LLM API)
# Set your key: export GROQ_API_KEY="your_key_here"
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

CATEGORIES = ["general", "coding", "ai", "career", "learning", "perseverance"]

FALLBACK_QUOTES = {
    "general": "The only way to do great work is to love what you do. — Steve Jobs",
    "coding": "First, solve the problem. Then, write the code. — John Johnson",
    "ai": "AI is not about replacing human intelligence. It's about amplifying it.",
    "career": "Your career is a marathon, not a sprint. Consistent effort compounds.",
    "learning": "The expert in anything was once a beginner who refused to quit.",
    "perseverance": "It always seems impossible until it's done. — Nelson Mandela",
}


def generate_quote_with_ai(category: str, context: str = "") -> dict:
    """Call Groq LLM to generate a fresh motivational quote."""
    prompt = f"""Generate ONE powerful motivational quote for someone learning AI Engineering.
Category: {category}
{f'Context: {context}' if context else ''}

Respond in this exact JSON format (no markdown, just JSON):
{{"quote": "the quote here", "author": "Author Name or 'AI Wisdom'", "insight": "one sentence why this matters for AI learners"}}"""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.9,
            max_tokens=200,
        )
        import json
        text = response.choices[0].message.content.strip()
        return json.loads(text)
    except Exception as e:
        # Fallback if API key not set or rate limited
        fallback = FALLBACK_QUOTES.get(category, FALLBACK_QUOTES["general"])
        parts = fallback.rsplit(" — ", 1)
        return {
            "quote": parts[0],
            "author": parts[1] if len(parts) > 1 else "Unknown",
            "insight": "Keep pushing forward on your AI engineering journey!",
            "note": f"(Using fallback — set GROQ_API_KEY for AI-generated quotes. Error: {str(e)[:50]})"
        }


@app.get("/", response_class=HTMLResponse)
async def home():
    """Serve a simple UI for the quote server."""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>🚀 AI Quote Server</title>
        <style>
            body { font-family: 'Segoe UI', sans-serif; background: #0D1B2A; color: #E0E0E0;
                   display: flex; flex-direction: column; align-items: center;
                   min-height: 100vh; margin: 0; padding: 40px 20px; box-sizing: border-box; }
            h1 { color: #4FC3F7; font-size: 2rem; margin-bottom: 5px; }
            p.sub { color: #90CAF9; margin-bottom: 30px; }
            .card { background: #132237; border: 1px solid #1B6CA8; border-radius: 12px;
                    padding: 30px; max-width: 600px; width: 100%; margin-bottom: 20px; }
            .quote { font-size: 1.3rem; color: #FFFFFF; font-style: italic; line-height: 1.6; }
            .author { color: #4FC3F7; margin-top: 12px; font-weight: bold; }
            .insight { color: #80DEEA; margin-top: 10px; font-size: 0.9rem; }
            select, button { padding: 10px 20px; border-radius: 8px; font-size: 1rem;
                             margin: 5px; cursor: pointer; }
            select { background: #1B2A3B; color: #E0E0E0; border: 1px solid #1B6CA8; }
            button { background: #1B6CA8; color: white; border: none; }
            button:hover { background: #4FC3F7; color: #0D1B2A; }
            .endpoints { text-align: left; font-size: 0.85rem; color: #90CAF9; }
            code { background: #0A0F1A; padding: 2px 6px; border-radius: 4px; color: #4FC3F7; }
        </style>
    </head>
    <body>
        <h1>🚀 AI Motivational Quote Server</h1>
        <p class="sub">Week 1 Assignment — AI Engineering Fast Track 2026</p>
        <div class="card">
            <select id="category">
                <option value="general">General</option>
                <option value="coding">Coding</option>
                <option value="ai" selected>AI Engineering</option>
                <option value="career">Career</option>
                <option value="learning">Learning</option>
                <option value="perseverance">Perseverance</option>
            </select>
            <button onclick="getQuote()">✨ Get Quote</button>
            <div id="result" style="margin-top:20px;"></div>
        </div>
        <div class="card endpoints">
            <b>API Endpoints:</b><br><br>
            <code>GET /quote</code> — Random category quote<br>
            <code>GET /quote?category=ai</code> — Category-specific quote<br>
            <code>GET /quote?category=coding&context=debugging</code> — Contextual quote<br>
            <code>GET /docs</code> — Interactive Swagger UI
        </div>
        <script>
            async function getQuote() {
                const cat = document.getElementById('category').value;
                document.getElementById('result').innerHTML = '<p style="color:#90CAF9">Generating...</p>';
                const res = await fetch(`/quote?category=${cat}`);
                const data = await res.json();
                document.getElementById('result').innerHTML = `
                    <div class="quote">"${data.quote}"</div>
                    <div class="author">— ${data.author}</div>
                    <div class="insight">💡 ${data.insight}</div>
                    ${data.note ? `<div style="color:#FF7043;font-size:0.8rem;margin-top:8px">${data.note}</div>` : ''}
                `;
            }
            getQuote();
        </script>
    </body>
    </html>
    """


@app.get("/quote")
async def get_quote(
    category: str = Query(default=None, description=f"Quote category: {', '.join(CATEGORIES)}"),
    context: str = Query(default="", description="Optional context (e.g. 'feeling stuck on debugging')"),
):
    """
    Get an AI-generated motivational quote.
    
    - **category**: Topic for the quote (general, coding, ai, career, learning, perseverance)
    - **context**: Optional personal context for a more tailored quote
    """
    if category not in CATEGORIES:
        category = random.choice(CATEGORIES)

    quote_data = generate_quote_with_ai(category, context)
    return {
        "category": category,
        **quote_data,
        "powered_by": "Groq + Llama3",
        "tip": "Try /docs for interactive API documentation"
    }


@app.get("/random")
async def random_quote():
    """Get a completely random motivational quote from any category."""
    category = random.choice(CATEGORIES)
    quote_data = generate_quote_with_ai(category)
    return {"category": category, **quote_data}


@app.get("/categories")
async def list_categories():
    """List all available quote categories."""
    return {
        "categories": CATEGORIES,
        "usage": "GET /quote?category=<category_name>"
    }


if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting AI Motivational Quote Server...")
    print("📖 Open http://localhost:8000 for the UI")
    print("📚 Open http://localhost:8000/docs for Swagger API docs")
    print("\n💡 Set GROQ_API_KEY env var for AI-generated quotes:")
    print("   Get free key at: https://console.groq.com\n")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)