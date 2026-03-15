import json
import uuid
from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
import os
from google.adk.models import LiteLlm

groq_model = LiteLlm(
    model="groq/llama-3.3-70b-versatile",  # <--- Just update this string!
    api_key=os.environ.get("GROQ_API_KEY")
)

stay_agent = Agent(
    name="stay_agent",
    model=groq_model,
    instruction="You are a hotel and accommodation expert. Always return your response in purely valid JSON format."
)

session_service = InMemorySessionService()
runner = Runner(agent=stay_agent, app_name="stay_app", session_service=session_service)

async def execute(request):
    user_id = "default_user"
    session_id = f"session_stay_{uuid.uuid4().hex}"
    
    await session_service.create_session(app_name="stay_app", user_id=user_id, session_id=session_id)
    
    prompt = (
        f"Suggest 3 specific hotels in {request.get('destination')} matching a budget of {request.get('budget')} INR. "
        f"For each, include Hotel Name, Price, Location, and a 1-sentence Description of amenities. "
        f"CRITICAL: Return ONLY valid JSON. Do not include any conversational text, pleasantries, or apologies."
    )
    message = types.Content(role="user", parts=[types.Part(text=prompt)])
    
    async for event in runner.run_async(user_id=user_id, session_id=session_id, new_message=message):
        if event.is_final_response():
            try:
                clean_text = event.content.parts[0].text.replace("```json", "").replace("```", "").strip()
                return json.loads(clean_text)
            except Exception as e:
                return {"stays": [], "parse_error": str(e)}