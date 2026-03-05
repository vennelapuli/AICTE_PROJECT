from dotenv import load_dotenv
load_dotenv()

import streamlit as st
import os
import google.generativeai as genai
from PIL import Image

GOOGLE_API_KEY="AIzaSyAy6N1ZcWTNJOhs6XK0oLziuzHAU6wDMIQ"
genai.configure(api_key=GOOGLE_API_KEY)

# Initialize session state for user profiles
if 'health_profile' not in st.session_state:
    st.session_state.health_profile = {
        'goals': 'Lose 10 pounds in 3 months\nImprove cardiovascular health',
        'conditions': 'None',
        'routines': '30-minute walk 3x/week',
        'preferences': 'Vegetarian\nLow carb',
        'restrictions': 'No dairy\nNo nuts'
    }

# Function to get a response from the model
def get_gemini_response(input_prompt, image_data=None):
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    content=[input_prompt]
    
    if image_data:
        content.extend(image_data)

    try:
        response = model.generate_content(content)
        return response.text
    except Exception as e:
        return f"Error generating response: {str(e)}"

def input_image_setup(uploaded_file):
    if uploaded_file is not None:
        bytes_data = uploaded_file.getvalue()
        image_parts = [{
            "mime_type": uploaded_file.type,
            "data": bytes_data
        }]
        return image_parts
    return None

# App layout
st.set_page_config(page_title="AI Health Companion", layout="wide")
st.header(" AI Health Companion")

# Sidebar for health profile
with st.sidebar:
    st.subheader("Your Health Profile")
    
    health_goals = st.text_area("Health Goals",
                                 value=st.session_state.health_profile['goals'])
    medical_conditions = st.text_area("Medical Conditions",
                                       value=st.session_state.health_profile['conditions'])
    fitness_routines = st.text_area("Fitness Routines",
                                     value=st.session_state.health_profile['routines'])
    food_preferences = st.text_area("Food Preferences",
                                     value=st.session_state.health_profile['preferences'])
    restrictions = st.text_area("Dietary Restrictions",
                                 value=st.session_state.health_profile['restrictions'])

    if st.button("Update Profile"):
        st.session_state.health_profile = {
            'goals': health_goals,
            'conditions': medical_conditions,
            'routines': fitness_routines,
            'preferences': food_preferences,
            'restrictions': restrictions
        }
        st.success("Profile updated!")

# Main content area
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Meal Planning", "Food Analysis", "Health Insights","Recipe Generator","Calorie Calculator"])
#Tab1
with tab1:
    st.subheader("Personalized Meal Planning")

    col1, col2 = st.columns(2)

    with col1:
        st.write("### Your Current Needs")
        user_input = st.text_area("Describe any specific requirements for your meals",
                                  placeholder="e.g., 'I need quick meals for work,under 20 minutes")
                                  
    with col2:
        st.write("### Your Health Profile")
        st.json(st.session_state.health_profile)

    if st.button("Generate Personalized Meal Plan"):
        if not any(st.session_state.health_profile.values()):
            st.warning("Please complete your health profile in the sidebar first.")
        else:
            with st.spinner("Creating your personalized meal plan..."):
                # Construct the prompt
                prompt = f"""
                Create a personalized meal plan based on the following health profile:

                Health Goals: {st.session_state.health_profile['goals']}
                Medical Conditions: {st.session_state.health_profile['conditions']}
                Fitness Routines: {st.session_state.health_profile['routines']}
                Food Preferences: {st.session_state.health_profile['preferences']}
                Dietary Restrictions: {st.session_state.health_profile['restrictions']}
                
                Additional requirements: {user_input if user_input else "None"}

                Provide:
                1. A 7-day meal plan with breakfast, lunch, dinner, and snacks
                2. Nutritional breakdown for each day (calories, Protein,Carbs,Fats)
                3. Contextual explanations for why each meal was chosen
                4. Shopping list organized by category
                5. Preparation tips and time-saving suggestions

                Format the output clearly with headings and bullet points.
                """

                response = get_gemini_response(prompt)

                st.subheader("Your Personalized Meal Plan")
                st.markdown(response)

                #Add download_button
                st.download_button(
                    label="Download Meal Plan",
                    data=response,
                    file_name="personalized_meal_plan.txt",
                    mime="text/plain"
                )

#Tab2
with tab2:
    st.subheader("Food Analysis")

    uploaded_file=st.file_uploader("Upload an image of your food",type=["jpg","jpeg","png"])

    if uploaded_file is not None:
        image=Image.open(uploaded_file)
        st.image(image,caption="Uploaded Food Image.",use_column_width=True)

        if st.button("Analyze Food"):
            with st.spinner("Analyzing food image..."):
                image_data=input_image_setup(uploaded_file)

                prompt=f"""
                You are an expert nutritionist.Analyze this food image.

                Provide detailed information about:
                -Estimated calories
                -Macronutrient breakdown
                -Potential health benefits
                -Any concerns based on common dietary restrictions
                -Suggested portion sizes

                If the food contains multiple items,analyze each separately.
                """
                response=get_gemini_response(prompt,image_data)
                st.subheader("Food Analysis Results")
                st.markdown(response) 
#Tab3
with tab3:
    st.subheader("Health Insights")
    
    health_query=st.text_input("Ask any health/nutrition-related question",placeholder="e.g., 'How can I improve my gut health'")

    if st.button("Get Expert Insights"):
        if not health_query:
            st.warning("Please enter a health question")
        else:
            with st.spinner("Reaserching your question...."):
                prompt=f"""
                You are a certified nutritionist and health expert.
                Provide detailed, science-backed insights about:
                {health_query}

                consider the user's health profile:
                {st.session_state.health_profile}

                Include:
                1.Clear explanation of the science
                2.Practical recommendations
                3.Any relevant precautions
                4.References to studies (when applicable)
                5.Suggested foods/supplements if appropriate

                Use simple language but maintain accuracy.
                """  
                response=get_gemini_response(prompt)
                st.subheader("Expert Health Insights")
                st.markdown(response)
#Tab4
with tab4:
    st.subheader("Healthy Recipe Generator")

    ingredients = st.text_area(
        "Enter ingredients you have",
        placeholder="e.g., tomato, rice, spinach, eggs"
    )

    diet_type = st.selectbox(
        "Diet Type",
        ["Any", "Vegetarian", "Vegan", "High Protein", "Low Carb"]
    )

    cooking_time = st.selectbox(
        "Maximum Cooking Time",
        ["15 minutes", "30 minutes", "45 minutes", "1 hour"]
    )

    if st.button("Generate Healthy Recipe"):
        if not ingredients:
            st.warning("Please enter ingredients.")
        else:
            with st.spinner("Generating recipe..."):

                prompt = f"""
                Create a healthy recipe using these ingredients:
                {ingredients}

                Diet type: {diet_type}
                Cooking time: {cooking_time}

                Provide:
                1. Recipe name
                2. Ingredients list
                3. Step-by-step cooking instructions
                4. Estimated calories
                5. Health benefits
                """

                response = get_gemini_response(prompt)

                st.subheader("Generated Recipe")
                st.markdown(response)

