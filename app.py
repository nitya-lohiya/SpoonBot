#Importing Libraries and Setting Up
import streamlit as st
import google.generativeai as genai
import requests
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

st.markdown("# 🥗 SpoonBot : Allergy-Friendly Recipe Finder")
st.sidebar.markdown("### Your one place for customized, allergy-friendly recipes.")
st.sidebar.info("Ask me anything about recipes, cooking tips, and ingredient substitutions!")

#Configuring Google API Key
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
if not GOOGLE_API_KEY:
    st.error("Google API key not found. Please set GOOGLE_API_KEY in your .env file.")
    st.stop()
genai.configure(api_key=GOOGLE_API_KEY)

# Configuring Spoonacular API Key
SPOONACULAR_API_KEY = os.getenv('SPOONACULAR_API_KEY')
if not SPOONACULAR_API_KEY:
    st.error("Spoonacular API key not found. Please set SPOONACULAR_API_KEY in your .env file.")
    st.stop()

#Initializing Generative AI Model
geminiModel=genai.GenerativeModel("gemini-2.5-flash") 
chat = geminiModel.start_chat(history=[])

#Spoonacular Integration
def get_recipe(query, intolerances=None, number_of_results = 3):
      base_url = "https://api.spoonacular.com/recipes/complexSearch"
      params = {
        'apiKey': SPOONACULAR_API_KEY,
        'query': query,
        'number': number_of_results
      }
      if intolerances:
        params['intolerances'] = ",".join(intolerances)  # e.g. "gluten,egg,peanut"

      response = requests.get(base_url, params=params)
      data = response.json()

      if response.status_code != 200:
        st.error(f"Spoonacular API error: {data.get('message', 'Unknown error')}")
        return None
      
      if 'results' in data:
          return data['results']
      else:
          return None

def get_recipe_details(recipe_id):
    """Fetch detailed recipe info (ingredients, steps)."""
    url = f"https://api.spoonacular.com/recipes/{recipe_id}/information"
    params = {'apiKey': SPOONACULAR_API_KEY}
    response = requests.get(url, params=params)
    return response.json()

#Function to generate response from Gemini-2.5-flash

def get_gemini_response(query, intolerances=None):
    """Intelligently handle user requests — recipe or general query."""
    # Basic check if user is asking for a recipe
    if "recipe" in query.lower() or "how to make" in query.lower():
        recipes = get_recipe(query, intolerances=intolerances)
        if recipes:
            recipe_info = []
            for recipe in recipes:
                details = get_recipe_details(recipe['id'])
                ingredients = "\n".join(
                    [f"- {ing['original']}" for ing in details.get('extendedIngredients', [])]
                )
                steps = "\n".join(
                    [f"{step['number']}. {step['step']}" for step in details.get('analyzedInstructions', [{}])[0].get('steps', [])]
                )

                recipe_info.append(
                    f"🍽️ **{details['title']}**\n\n**Ingredients:**\n{ingredients}\n\n**Instructions:**\n{steps}"
                )
            return recipe_info
        else:
            return ["Sorry, I couldn’t find any recipes for that."]

    # Otherwise use Gemini chat
    else:
        instantResponse = chat.send_message(query, stream=True)
        return instantResponse


#User Interface and Interaction

st.header("🍳 Your one place for customized, allergy-friendly recipies!")

if 'chat_history' not in st.session_state:
    st.session_state['chat_history'] = []

st.sidebar.subheader("Filter by Allergies / Intolerances")
allergy_options = [
    "dairy", "egg", "gluten", "peanut", "seafood",
    "sesame", "shellfish", "soy", "sulfite", "tree nut", "wheat"
]

selected_allergies = [
    allergy for allergy in allergy_options if st.sidebar.checkbox(allergy.capitalize(), value=False)
]

inputText=st.text_input("What would you like to make today?", key="input")
submitButton=st.button("Find Recipe")

if submitButton and inputText:
    output = get_gemini_response(inputText, intolerances=selected_allergies)
    st.session_state['chat_history'].append(("You", inputText))
    st.subheader("🍴 Here's what I found for you:")
    if isinstance(output, list): # Spoonacular recipes
       for recipe_text in output:
           st.markdown(recipe_text)
    else:  # Gemini chat responses
       for outputChunk in output:
           st.write(outputChunk.text)


st.subheader("💬 Chat History")
for role, text in st.session_state['chat_history']:
    st.write(f"{role}: {text}")


