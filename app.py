import streamlit as st
from google import genai
from dotenv import load_dotenv
from PIL import Image
import os
import time

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    st.error("❌ GOOGLE_API_KEY not found in .env file. Please add it.")
    st.stop()

client = genai.Client(api_key=api_key)

st.set_page_config(page_title="EcoLens - Waste Classifier", page_icon="♻️")
st.title("♻️ EcoLens — Waste Classifier")
st.write("Upload an image of waste to find out if it's **Recyclable**, **Organic**, or **Hazardous**.")

uploaded_file = st.file_uploader("Choose an image", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Image", width="stretch")

    if st.button("🔍 Classify Waste"):
        with st.spinner("Analyzing image…"):
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=[
                            "You are an expert in waste management. Analyze this image. "
                            "Tell me if it is Recyclable, Organic, or Hazardous. "
                            "Then provide 1 sentence on how to dispose of it.",
                            image,
                        ],
                    )
                    st.subheader("Result")
                    st.markdown(response.text)
                    break
                except Exception as e:
                    error_msg = str(e).lower()
                    if "429" in error_msg or "resourceexhausted" in error_msg or "quota" in error_msg:
                        if attempt < max_retries - 1:
                            st.warning(f"⏳ Rate limited. Retrying in 5 seconds… (attempt {attempt + 2}/{max_retries})")
                            time.sleep(5)
                        else:
                            st.error(
                                "❌ **Quota Exhausted**\n\n"
                                "You have used up your API quota. Try these steps:\n"
                                "1. Wait a few minutes and try again\n"
                                "2. Generate a new API key at https://aistudio.google.com/apikey\n"
                                "3. Update your `.env` file with the new key"
                            )
                    elif "connect" in error_msg or "network" in error_msg or "dns" in error_msg or "offline" in error_msg or "unreachable" in error_msg or "connection" in error_msg:
                        st.error(
                            "🌐 **No Internet Connection**\n\n"
                            "EcoLens needs an internet connection to classify waste images. "
                            "Please check your Wi-Fi or network connection and try again."
                        )
                        break
                    elif "404" in error_msg or "not found" in error_msg or "not_found" in error_msg:
                        st.error(
                            "⚠️ **Model Not Available**\n\n"
                            "The AI model is currently unavailable. "
                            "Please try again later or contact support."
                        )
                        break
                    elif "403" in error_msg or "permission" in error_msg or "forbidden" in error_msg:
                        st.error(
                            "🔒 **Access Denied**\n\n"
                            "Your API key does not have permission to use this model. "
                            "Please check your API key in the `.env` file."
                        )
                        break
                    else:
                        st.error(
                            "❌ **Something Went Wrong**\n\n"
                            "An unexpected error occurred. Please check your internet connection "
                            "and try again. If the problem persists, restart the app."
                        )
                        break
