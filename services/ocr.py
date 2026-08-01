from openai import OpenAI
from dotenv import load_dotenv
import base64, json, os

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

DIABETES_PROMPT = """
You are a medical lab report analyzer.
Extract the following diabetes-related values from this report and return JSON only.
Use null for any missing value.
Format:
{
    "gender": value or null,
    "age": value or null,
    "hypertension": value or null,
    "heart_disease": value or null,
    "smoking_history": value or null,
    "bmi": value or null,
    "HbA1c_level": value or null,
    "blood_glucose_level": value or null
}
Return JSON only, no extra text, no markdown.
"""


def encode_image(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def extract_Diabetes_values(image_path: str) -> dict:
    base64_image = encode_image(image_path)

    response = client.chat.completions.create(
        model="google/gemini-2.5-flash-image",
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": DIABETES_PROMPT},
                {"type": "image_url", "image_url": {
                    "url": f"data:image/jpeg;base64,{base64_image}"
                }}
            ]
        }]
    )

    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(raw)


def generate_clinical_note(diagnosis: str, lab_values: dict) -> str:
    # تجهيز البيانات عشان الـ AI يفهمها بسهولة
    values_summary = ", ".join([f"{k}: {v}" for k, v in lab_values.items() if v is not None])
    
   
    prompt = f"""
    You are a professional medical assistant. 
    Based on the Diabetes diagnosis: "{diagnosis}" and these lab values: ({values_summary}), 
    provide a very brief, friendly, and professional comment in Arabic.
    The comment should explain what the diagnosis means and give a simple, helpful health tip.
    Keep it under 2 sentences.
    """
    
    try:
        response = client.chat.completions.create(
            model="google/gemini-2.0-flash-exp",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        
        print(f"Error generating clinical note: {e}")
        return "يرجى مراجعة هذه النتائج مع طبيب مختص للحصول على تشخيص دقيق."