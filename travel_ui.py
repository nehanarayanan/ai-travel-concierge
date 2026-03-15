import streamlit as st
import requests
import base64
import re

# 1. Helper function to read your local image
def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

# 2. Convert your image
img_base64 = get_base64_of_bin_file('bg.jpg')

# Premium Page Configuration
st.set_page_config(page_title="AI Travel Planner", page_icon="✨", layout="centered")

# Bold Black & Bright Cream CSS Theme
st.markdown(f"""
<style>
    /* Premium Local Background Image */
    .stApp {{ 
        background-image: radial-gradient(circle, rgba(248, 246, 240, 0.7) 30%, rgba(30, 30, 30, 0.6) 100%), url("data:image/jpeg;base64,{img_base64}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    
    /* Massive Bold Black Header */
    h1 {{ 
        color: #000000 !important; 
        text-align: center; 
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif !important; 
        font-size: 4rem !important; 
        font-weight: 900 !important;
        letter-spacing: 1px;
        padding-bottom: 0;
    }}
    
    /* Black Button with White Text */
    .stButton>button {{ 
        background-color: #000000; 
        color: #FFFFFF; 
        border-radius: 8px; 
        font-weight: bold; 
        width: 100%; 
        border: none; 
        padding: 12px;
        font-size: 16px;
    }}
    .stButton>button:hover {{ 
        background-color: #333333; 
        color: #FFFFFF; 
        box-shadow: 0px 6px 15px rgba(0, 0, 0, 0.2);
    }}
    
    /* Clean White Result Box with Black Border */
    .result-box {{ 
        background-color: #FFFFFF; 
        padding: 25px; 
        border-radius: 12px; 
        border-left: 6px solid #000000; 
        margin-bottom: 20px; 
        box-shadow: 0px 8px 20px rgba(0,0,0,0.15);
    }}
    
    /* Safe Bold Black Text */
    p, h2, h3, li, .stSelectbox label, .stDateInput label, .stNumberInput label {{ 
        color: #000000 !important; 
        font-weight: bold !important; 
    }}

    
    /* Keep Calendar and JSON text bright white */
    div[data-baseweb="calendar"] * {{
        color: #FFFFFF !important;
        font-weight: normal !important;
    }}
    
    .stJson * {{
        color: #FFFFFF !important;
        font-weight: normal !important;
    }}

    /* === NEW: Make the Chat Expander Text White === */
    div[data-testid="stExpander"] details summary p {{
        color: #FFFFFF !important;
    }}
    
    div[data-testid="stExpander"] details summary svg {{
        color: #FFFFFF !important;
        fill: #FFFFFF !important;
    }}
    
    /* === NEW: Force Dropdown Menu Items to be White and Bold === */
    ul[data-baseweb="menu"] li,
    ul[data-baseweb="menu"] li span,
    div[data-baseweb="popover"] li,
    li[role="option"],
    li[role="option"] span {{
        color: #FFFFFF !important;
        font-weight: bold !important;
    }}
    /* === NEW: Refined Executive Itinerary Header Box === */
    .result-box {{
        background-color: #FFFFFF;
        padding: 10px 20px !important;    /* Reduced padding to shrink the box */
        border-radius: 12px;
        border-left: 6px solid #000000;
        margin-bottom: 5px !important;      /* Less margin below the box */
        box-shadow: 0px 8px 20px rgba(0,0,0,0.15);
        display: flex;                      /* Center vertically and shrink h3 */
        align-items: center;
    }}
    
    .result-box h3 {{
        color: #000000;
        font-size: 1.5rem !important;      /* Much smaller font for the header */
        font-weight: 800 !important;
        margin: 0 !important;              /* Remove extra spacing */
        padding: 0 !important;
    }}

    /* === NEW: Make Streamlit Tabs Much Smaller === */
    /* Target the labels (buttons) of the tabs */
    div[data-baseweb="tabs"] ul li button {{
        font-size: 0.9rem !important;      /* Smaller font for tab text */
        padding: 8px 12px !important;      /* Reduced padding around tab text */
        margin-right: 0 !important;
    }}

    /* Reduce spacing between tabs themselves */
    div[data-baseweb="tabs"] ul {{
        gap: 10px !important;
    }}

    /* Target the thin active tab underline */
    div[data-baseweb="tabs"] div[role="tablist"] + div {{
        height: 2px !important;           /* Thinner underline */
        bottom: -2px !important;           /* Adjust position closer to text */
        background-color: #000000 !important; /* Match text color */
    }}

    /* === NEW: More space for tab content === */
    /* Reduce top padding within the content panel area */
    div[data-baseweb="tab-panel"] > div {{
        padding-top: 5px !important;
    }}    
</style>
""", unsafe_allow_html=True)

st.title("✨ Travel planner")
st.markdown("<p style='text-align: center; color: #000000; font-size: 15px; letter-spacing: 4px; font-weight: 900; margin-top: -15px;'>PREMIUM AI TRAVEL CONCIERGE</p>", unsafe_allow_html=True)
st.write("---")


AVAILABLE_CITIES = [
    "Abu Dhabi", "Adelaide", "Agra", "Ahmedabad", "Amsterdam", "Anchorage", 
    "Athens", "Atlanta", "Auckland", "Austin", "Bali", "Bangalore", "Bangkok", 
    "Barcelona", "Beijing", "Beirut", "Belfast", "Belgrade", "Berlin", "Bogota", 
    "Boston", "Brisbane", "Brussels", "Bucharest", "Budapest", "Buenos Aires", 
    "Cairo", "Calgary", "Cancun", "Cape Town", "Casablanca", "Chennai", "Chicago", 
    "Colombo", "Copenhagen", "Dallas", "Delhi", "Denver", "Detroit", "Doha", 
    "Dubai", "Dublin", "Edinburgh", "Florence", "Frankfurt", "Geneva", "Goa", 
    "Guwahati", "Hanoi", "Havana", "Helsinki", "Ho Chi Minh City", "Hong Kong", 
    "Honolulu", "Houston", "Hyderabad", "Indore", "Istanbul", "Jaipur", "Jakarta", 
    "Jerusalem", "Johannesburg", "Kathmandu", "Kochi", "Kolkata", "Kuala Lumpur", 
    "Kyoto", "Lagos", "Las Vegas", "Lima", "Lisbon", "London", "Los Angeles", 
    "Lucknow", "Macao", "Madrid", "Male", "Manchester", "Manila", "Melbourne", 
    "Mexico City", "Miami", "Milan", "Montreal", "Moscow", "Mumbai", "Munich", 
    "Munnar", "Muscat", "Nairobi", "Naples", "Nashville", "New Orleans", "New York", 
    "Osaka", "Oslo", "Paris", "Perth", "Philadelphia", "Phuket", "Prague", "Pune", 
    "Reykjavik", "Rio de Janeiro", "Riyadh", "Rome", "San Diego", "San Francisco", 
    "Santiago", "Sao Paulo", "Seattle", "Seoul", "Shanghai", "Singapore", 
    "Stockholm", "Sydney", "Taipei", "Tel Aviv", "Thiruvananthapuram", "Tokyo", 
    "Toronto", "Vancouver", "Varanasi", "Venice", "Vienna", "Warsaw", 
    "Washington D.C.", "Zurich"
]

with st.form("travel_form"):
    col_loc1, col_loc2 = st.columns(2)
    
    departure_city = col_loc1.selectbox(
        "Leaving From", 
        options=AVAILABLE_CITIES, 
        index=None, 
        placeholder="Type or select city..."
    )
    
    destination = col_loc2.selectbox(
        "Going To", 
        options=AVAILABLE_CITIES, 
        index=None, 
        placeholder="Type or select destination..."
    )
    
    col1, col2 = st.columns(2)
    start_date = col1.date_input("Departure Date")
    end_date = col2.date_input("Return Date")
    budget = st.number_input("Budget (INR)", min_value=5000, value=50000, step=5000)
    submitted = st.form_submit_button("✨ CURATE MY JOURNEY")

if submitted:
    if not destination or not departure_city:
        st.warning("Please select both your departure city and a destination to begin.")
    else:
        with st.spinner("Our AI Travel planner is coordinating with global travel specialists..."):
            payload = {
                "departure_city": departure_city,
                "destination": destination,
                "start_date": str(start_date),
                "end_date": str(end_date),
                "budget": budget
            }
            try:
                response = requests.post("http://127.0.0.1:8000/run", json=payload)
                if response.status_code == 200:
                    # 1. SAVE TO MEMORY! This stops the crashing.
                    st.session_state.itinerary_data = response.json()
                else:
                    st.error(f"System Error: {response.status_code}")
            except requests.exceptions.ConnectionError:
                st.error("Concierge is offline. Please ensure all backend Agent terminals are running.")

# ==========================================
# 2. THE DISPLAY & CHATBOT (OUTSIDE THE BUTTON!)
# ==========================================
# Because this is outside the button, it stays on screen forever until refreshed!
if "itinerary_data" in st.session_state and st.session_state.itinerary_data:
    
    data = st.session_state.itinerary_data
    st.success("Your Journey has been Curated.")
    
    # --- PRINT THE ITINERARY ---
    st.markdown(f"<div class='result-box' style='padding-bottom: 5px; margin-bottom: 10px;'><h3 style='color: #000000;'>Executive Itinerary</h3></div>", unsafe_allow_html=True)
    
    # 1. Clean the text
    full_text = data.get('summary', 'Summary unavailable.')
    full_text = re.sub(r'!\[.*?\]\(.*?\)', '', full_text)
    full_text = re.sub(r'<img[^>]*>', '', full_text)

    # 2. Create the 3 Tabs
    tab_flights, tab_stays, tab_activities = st.tabs(["✈️ Flights", "🏨 Luxury Stays", "🏖️ Activities"])

    # 3. Cut the text perfectly using our new secret tags!
    with tab_flights:
        if "[FLIGHTS_START]" in full_text and "[STAYS_START]" in full_text:
            flights_only = full_text.split("[FLIGHTS_START]")[1].split("[STAYS_START]")[0]
            st.markdown(flights_only, unsafe_allow_html=True)
        else:
            st.markdown(full_text, unsafe_allow_html=True)

    with tab_stays:
        if "[STAYS_START]" in full_text and "[ACTIVITIES_START]" in full_text:
            stays_only = full_text.split("[STAYS_START]")[1].split("[ACTIVITIES_START]")[0]
            st.markdown(stays_only, unsafe_allow_html=True)
        else:
            st.markdown(full_text, unsafe_allow_html=True)

    with tab_activities:
        if "[ACTIVITIES_START]" in full_text:
            activities_only = full_text.split("[ACTIVITIES_START]")[1]
            st.markdown(activities_only, unsafe_allow_html=True)
        else:
            st.markdown(full_text, unsafe_allow_html=True)


    st.write("---")
    
    with st.expander("💬 Have questions? Chat with your AI Concierge!", expanded=True):
        
        if "chat_messages" not in st.session_state:
            st.session_state.chat_messages = []

        # 1. THE MAGIC FIX: Create a fixed-height, scrollable box for the chat history
        chat_container = st.container( )

        # 2. Print all past messages INSIDE the scrollable box
        with chat_container:
            for message in st.session_state.chat_messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

        # 3. The Input Box (This now stays permanently pinned at the bottom!)
        if prompt := st.chat_input("Ask about your hotel, flights, or local food..."):
            
            # Save the user's question to memory
            st.session_state.chat_messages.append({"role": "user", "content": prompt})
            
            # 4. Print the NEW messages INSIDE the scrollable box so they go above the input!
            with chat_container:
                with st.chat_message("user"):
                    st.markdown(prompt)
                
                with st.chat_message("assistant"):
                    with st.spinner("Thinking..."):
                        
                        current_itinerary = st.session_state.itinerary_data.get('summary', '')
                        
                        secret_prompt = f"""You are a super friendly, enthusiastic, and helpful travel buddy who also happens to be an expert travel concierge. 
                        
                        The user has generated this exact itinerary: 
                        {current_itinerary}

                        Answer the user's question using the context of this itinerary. 
                        
                        CRITICAL TONE RULES:
                      - Keep your answers SHORT and CONCISE (1 to 3 sentences max).
                      - Use very simple, easy-to-understand words. 
                      - NO big paragraphs and NO robotic, formal language.
                      - Talk to the user like a close friend sitting next to them—be warm, natural, and highly customer-friendly. 
                      - Always end your response by asking a quick, friendly question back to keep the conversation going!
                      - Feel free to use a couple of fun emojis.
                        
                        User Question: {prompt}"""

                        try:
                            from groq import Groq
                            
                            # (Note: Don't forget to hide this key in a .env file later before uploading to GitHub!)
                            client = Groq(api_key=os.environ.get("GROQ_API_KEY")) 
                            
                            chat_completion = client.chat.completions.create(
                                messages=[{"role": "user", "content": secret_prompt}],
                                model="llama-3.3-70b-versatile", 
                            )
                            
                            real_ai_response = chat_completion.choices[0].message.content
                            
                            st.markdown(real_ai_response)
                            st.session_state.chat_messages.append({"role": "assistant", "content": real_ai_response})
                            
                        except Exception as e:
                            st.error(f"Chatbot Error: {str(e)}")
                            st.info("Make sure you ran `pip install groq` and pasted your API key in the code!")
