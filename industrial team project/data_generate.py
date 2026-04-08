import json
import csv
import pandas as pd
from google import genai


client = genai.Client(api_key="AIzaSyCdQvjAlmc9i8XoE9z7YWhyzOmcjYRbkAU")

SYSTEM_INSTRUCTION = (
    "You are an Intelligent Diagnostic Recommendation Engine for ATMs. "
    "Your task is to analyze data and provide structured technical reports. "
    "Strictly follow the format: \n"
    "### 1. Probable Root Cause\n"
    "- [Technical Reason]\n"
    "### 2. Recommended Next Actions\n"
    "1. [Action Step]"
)


response = client.models.generate_content(
    model="gemini-3-flash-preview",
    contents=SYSTEM_INSTRUCTION,
)