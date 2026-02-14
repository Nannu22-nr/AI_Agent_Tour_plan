import streamlit as st
import asyncio
from manager import TourManager
import google.generativeai as genai
from pathlib import Path
from gtts import gTTS
import tempfile
import os

def tts(text, location):
    """Convert text to speech using gTTS (Google Text-to-Speech)"""
    try:
        # Create temp directory if it doesn't exist
        temp_dir = Path("temp_audio")
        temp_dir.mkdir(exist_ok=True)
        
        # Create speech file path
        speech_file_path = temp_dir / f"{location.lower().replace(' ', '_')}_tour.mp3"
        
        # Generate speech using gTTS
        tts = gTTS(text=text, lang='en', slow=False)
        tts.save(str(speech_file_path))
        
        return speech_file_path
    except Exception as e:
        st.error(f"Error generating speech: {str(e)}")
        return None

def run_async(func, *args, **kwargs):
    try:
        return asyncio.run(func(*args, **kwargs))
    except RuntimeError:
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(func(*args, **kwargs))

# Set page config for a better UI
st.set_page_config(
    page_title="AI Audio Tour Agent - Gemini",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Sidebar for API key
with st.sidebar:
    st.title("🔑 Settings")
    api_key = st.text_input("Google Gemini API Key:", type="password")
    if api_key:
        st.session_state["GEMINI_API_KEY"] = api_key
        genai.configure(api_key=api_key)
        st.success("API key saved!")
    
    st.markdown("---")
    st.markdown("### 📋 How to get an API key")
    st.markdown("""
    1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
    2. Sign in with your Google account
    3. Click "Create API Key"
    4. Copy and paste it here
    """)
    
    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.markdown("""
    This app uses:
    - **Gemini 2.5 Flash** for tour generation
    - **gTTS** for text-to-speech
    """)

# Main content
st.title("🎧 AI Audio Tour Agent - Powered by Gemini")
st.markdown("""
    <div style='padding: 20px; border-radius: 10px; margin-bottom: 20px;'>
        <h3>Welcome to your personalized audio tour guide!</h3>
        <p>I'll help you explore any location with an engaging, natural-sounding tour tailored to your interests, using by Google's Gemini 2.5 Flash model.</p>
    </div>
""", unsafe_allow_html=True)

# Create a clean layout with cards
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### 📍 Where would you like to explore?")
    location = st.text_input("", placeholder="Enter a city, landmark, or location...", key="location_input")
    
    st.markdown("### 🎯 What interests you?")
    interests = st.multiselect(
        "",
        options=["History", "Architecture", "Culinary", "Culture"],
        default=["History", "Architecture"],
        help="Select the topics you'd like to learn about"
    )

with col2:
    st.markdown("### ⏱️ Tour Settings")
    duration = st.slider(
        "Tour Duration (minutes)",
        min_value=5,
        max_value=60,
        value=10,
        step=5,
        help="Choose how long you'd like your tour to be"
    )
    
    st.markdown("### 🎙️ Voice Style")
    voice_style = st.selectbox(
        "Guide's Personality",
        options=["Friendly & Casual", "Professional & Detailed", "Enthusiastic & Energetic"],
        help="Select the personality of your tour guide"
    )

# Map voice style to instructions
voice_instructions = {
    "Friendly & Casual": "Speak in a warm, friendly, and casual manner as if chatting with a friend. Use contractions and everyday language.",
    "Professional & Detailed": "Speak professionally with detailed explanations, like an expert guide. Use precise terminology and comprehensive descriptions.",
    "Enthusiastic & Energetic": "Speak with enthusiasm and energy to keep listeners excited and engaged. Use exclamations and vibrant language."
}

# Generate Tour Button
if st.button("🎧 Generate Tour", type="primary", use_container_width=True):
    if "GEMINI_API_KEY" not in st.session_state:
        st.error("Please enter your Google Gemini API key in the sidebar.")
    elif not location:
        st.error("Please enter a location.")
    elif not interests:
        st.error("Please select at least one interest.")
    else:
        # Create progress indicators
        status_placeholder = st.empty()
        progress_bar = st.progress(0)
        tour_container = st.container()
        
        with st.spinner(f"Creating your personalized tour of {location}..."):
            try:
                mgr = TourManager()
                final_tour = run_async(
                    mgr.run, location, interests, duration, voice_instructions[voice_style]
                )
                progress_bar.progress(50)

                # Display the tour content in an expandable section
                with tour_container:
                    with st.expander("📝 Tour Content", expanded=True):
                        st.markdown(final_tour)
                    
                    progress_bar.progress(75)
                    
                    # Generate audio
                    with st.spinner("🎙️ Generating audio tour..."):
                        tour_audio = tts(final_tour, location)
                        progress_bar.progress(100)
                    
                    if tour_audio and tour_audio.exists():
                        # Display audio player with custom styling
                        st.markdown("### 🎧 Listen to Your Tour")
                        st.audio(str(tour_audio), format="audio/mp3")
                        
                        # Add download button for the audio
                        with open(tour_audio, "rb") as file:
                            st.download_button(
                                label="📥 Download Audio Tour",
                                data=file,
                                file_name=f"{location.lower().replace(' ', '_')}_tour.mp3",
                                mime="audio/mp3",
                                use_container_width=True
                            )
                        
                        # Success message
                        st.success("✅ Tour generated successfully!")
                    else:
                        st.error("Failed to generate audio. Please try again.")
                        
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                st.info("Please check your API key and try again.")

# Footer
st.markdown("---")
