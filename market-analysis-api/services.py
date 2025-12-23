import os
from google import genai
from duckduckgo_search import DDGS
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

class MarketService:
    @staticmethod
    async def fetch_market_data(sector: str):
        """
        Fetches the latest 5 news articles and trends for the specified 
        Indian market sector using DuckDuckGo.
        """
        try:
            with DDGS() as ddgs:
                query = f"current market trends and trade opportunities in India {sector} sector 2024 2025"
                results = [r for r in ddgs.text(query, max_results=5)]
                
                if not results:
                    return "No recent search results found for this sector."
                
                return "\n".join([f"- {r['title']}: {r['body']}" for r in results])
        except Exception as e:
            return f"Search error: {str(e)}"

    @staticmethod
    async def analyze_with_gemini(sector: str, raw_data: str):
        """
        Uses the Gemini 2.0 Flash Lite model to process raw market data 
        into a structured Markdown report.
        """
        prompt = f"""
        Analyze the following real-time market data for the '{sector}' sector in India:
        
        {raw_data}
        
        Generate a professional Market Analysis Report in Markdown format including:
        1. Executive Summary
        2. Key Market Trends (Current)
        3. Specific Trade Opportunities
        4. Risk Assessment
        5. Future Outlook
        
        Ensure the report is structured for an investor and uses professional terminology.
        """
        
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash-lite", 
                contents=prompt
            )
            return response.text
        except Exception as e:
            if "429" in str(e):
                return "Error: Daily API quota exceeded. Please check Google AI Studio usage dashboard."
            return f"AI Analysis error: {str(e)}"