from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel
from fastapi import FastAPI


load_dotenv()
client=genai.Client()

app = FastAPI()

class Review(BaseModel):
    text: str

class Analysis(BaseModel):
    label: str
    score: int
    theme: str

@app.post("/analyze")
def analyze_review(review: Review):
    prompt = f'''
    Analyze the following review and provide a label, score, and theme:
    \n{review.text}
    \nPlease respond in JSON format with keys 'label', 'score', and 'theme'.
    \nlabel mmust be ''positive', 'negative', or 'neutral'.
    \nscore must be an integer between 1 and 5.
    \ntheme must be one lowercase word for the main opic.(for example delivery, test, price, quality, etc.)
    '''
    
    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Analysis,
        )
    
    )
    
    return response.parsed


