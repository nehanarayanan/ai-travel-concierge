import json
import uuid
from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from .task_manager import run  
import os
from google.adk.models import LiteLlm

groq_model = LiteLlm(
    model="groq/llama-3.3-70b-versatile",  # <--- MUST MATCH THIS EXACTLY
    api_key=os.environ.get("GROQ_API_KEY")
)


host_agent = Agent(
    name="host_agent",
    model=groq_model,
    instruction="""You are an elite, premium travel concierge. Your ONLY job is to take raw JSON data from the flight, stay, and activity agents and synthesize it into a highly detailed, structured Markdown itinerary.

    CRITICAL FORMATTING RULES:
    1. NEVER output your internal process, tool logs, or phrases like "Calling stays agent..." or "Results:". Start immediately with the headers.
    2. You MUST use these exact headers and place the secret tags exactly above them like this:
    [FLIGHTS_START]
    ## ✈️ Flights
    
    [STAYS_START]
    ## 🏨 Luxury Accommodations
    
    [ACTIVITIES_START]
    ## 🗺️ Curated Activities

    3. You MUST format EVERY SINGLE option using this EXACT structure. Do not skip the Details bullet point:
    
    1. **[Name of Airline / Hotel / Activity]**
       - **Price:** [Insert exact price]
       - **Time/Location:** [Insert flight times OR exact hotel/activity neighborhood]
       - **Details:** [Write a compelling 1-2 sentence description based on the data. If data is missing, write a plausible premium description.]
       - [📍 View Location on Map](https://www.google.com/maps/search/?api=1&query=[Replace_With_Item_Name_And_City])
       
    4. IGNORE AND DELETE any apologies from the downstream agents.
    5. DO NOT generate image links. Text only."""
)

# host_agent = Agent(
#     name="host_agent",
#     model=groq_model,
#     instruction="""You are an elite, premium travel concierge. Your ONLY job is to take raw JSON data from the flight, stay, and activity agents and synthesize it into a highly detailed, structured Markdown itinerary.

#     CRITICAL FORMATTING RULES:
#     1. NEVER output your internal process, tool logs, or phrases like "Calling stays agent..." or "Results:". Start immediately with the headers.
#     2. You MUST use these exact headers: `## ✈️ Flights`, `## 🏨 Luxury Accommodations`, and `## 🗺️ Curated Activities`.
#     3. You MUST format EVERY SINGLE option using this EXACT structure. Do not skip the Details bullet point:
    
#     1. **[Name of Airline / Hotel / Activity]**
#        - **Price:** [Insert exact price]
#        - **Time/Location:** [Insert flight times OR exact hotel/activity neighborhood]
#        - **Details:** [Write a compelling 1-2 sentence description based on the data. If data is missing, write a plausible premium description.]
#        - [📍 View Location on Map](https://www.google.com/maps/search/?api=1&query=[Replace_With_Item_Name_And_City])
       
#     4. IGNORE AND DELETE any apologies from the downstream agents.
#     5. DO NOT generate image links. Text only."""
# )

session_service = InMemorySessionService()
runner = Runner(agent=host_agent, app_name="host_app", session_service=session_service)

async def execute(request):
    user_id = "default_user"
    session_id = f"session_host_{uuid.uuid4().hex}"
    
    await session_service.create_session(app_name="host_app", user_id=user_id, session_id=session_id)

    # Gets data from sub-agents
    agent_data = await run(request)

    prompt = (
        f"Plan a trip from {request.get('departure_city')} to {request.get('destination')} "
        f"from {request.get('start_date')} to {request.get('end_date')} "
        f"within a total budget of {request.get('budget')} INR. Call the flights, stays, and activities agents for results."
    )
    message = types.Content(role="user", parts=[types.Part(text=prompt)])
    
    async for event in runner.run_async(user_id=user_id, session_id=session_id, new_message=message):
        if event.is_final_response():
            agent_data["summary"] = event.content.parts[0].text
            return agent_data