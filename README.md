✈️ Premium AI Travel Concierge

An intelligent, multi-agent travel planning application built to curate seamless, luxury travel itineraries. 

Instead of juggling multiple tabs for flights, hotels, and activities, this application uses an Agent-to-Agent (A2A) architecture to independently research and synthesize a complete trip based on your exact preferences.

 Key Features
* Multi-Agent Architecture: Specialized backend agents handle Flights, Luxury Stays, and Curated Activities independently before passing their data to a master "Host Agent" for synthesis.
* Dynamic UI Parsing: The frontend intelligently reads the AI's output and sorts it into a clean, tabbed Streamlit interface.
* Context-Aware AI Chatbot: A built-in virtual concierge that reads your specific generated itinerary, allowing you to ask hyper-local questions, check logistics, or request dynamic upgrades on the fly.

Tech Stack
* Frontend: Streamlit, Custom CSS
* Backend: Python, FastAPI, Google ADK
* LLM Provider: Groq (Llama-3-70b-versatile)
* Architecture: Agent2Agent (A2A) / Multi-Agent Systems

How to Run Locally
1. Clone the repository:
   ```bash
   git clone [https://github.com/nehanarayanan/ai-travel-concierge.git](https://github.com/nehanarayanan/ai-travel-concierge.git)
   cd ai-travel-concierge
