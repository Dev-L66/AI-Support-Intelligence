import os
from groq import Groq
from dotenv import load_dotenv


load_dotenv()

GROQ_API_KEY=os.environ["GROQ_API_KEY"]

GROQ_MODEL=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

groq_client = Groq(api_key=GROQ_API_KEY)