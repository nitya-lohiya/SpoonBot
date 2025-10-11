#Importing Libraries and Setting Up
import streamlit as st
import google.generativeai as genai

st.markdown("# Smart Recipe Substituter!")
st.sidebar.markdown("# Your one place for customized, allergy-friendly recipies!")

#Configuring Google API Key
key = "AIzaSyBtEPM4Bl0tioif-MtoP5ZoIc3FXt9jkn0"
GOOGLE_API_KEY = key
genai.configure(api_key=GOOGLE_API_KEY)

#Initializing Generative AI Model
geminiModel=genai.GenerativeModel("gemini-2.5-flash") 
chat = geminiModel.start_chat(history=[])

def get_gemini_response(query):
    #Sends the conversation history with the added message and returns the model's response.
    instantResponse=chat.send_message(query,stream=True)
    return instantResponse

#User Interface and Interaction

st.header("Your one place for customized, allergy-friendly recipies!")

if 'chat_history' not in st.session_state:
    st.session_state['chat_history'] = []

inputText=st.text_input("Input: ",key="input")
submitButton=st.button("Find Out!")

if submitButton and inputText:
    output=get_gemini_response(inputText)
    st.session_state['chat_history'].append(("You", inputText))
    st.subheader("Here's your answer: ")
    for outputChunk in output:
        st.write(outputChunk.text)
        st.session_state['chat_history'].append(("Bot", outputChunk.text))

st.subheader("Your Chat History is")
for role, text in st.session_state['chat_history']:
    st.write(f"{role}: {text}")


