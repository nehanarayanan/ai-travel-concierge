from common.a2a_client import call_agent

FLIGHT_URL = "http://127.0.0.1:8001/run"
STAY_URL = "http://127.0.0.1:8002/run"
ACTIVITIES_URL = "http://127.0.0.1:8003/run"

async def run(payload):
    print("HOST received payload:", payload)

    try:
        flights = await call_agent(FLIGHT_URL, payload)
    except Exception as e:
        flights = {"error": str(e)}

    try:
        stay = await call_agent(STAY_URL, payload)
    except Exception as e:
        stay = {"error": str(e)}

    try:
        activities = await call_agent(ACTIVITIES_URL, payload)
    except Exception as e:
        activities = {"error": str(e)}

    print("Flights response:", flights)
    print("Stay response:", stay)
    print("Activities response:", activities)

    return {
        "flights": flights,
        "stay": stay,
        "activities": activities
    }
