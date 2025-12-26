import streamlit as st

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate

import os
from dotenv import load_dotenv
load_dotenv()
os.environ['GOOGLE_API_KEY']=os.getenv('gemini')

st.set_page_config(page_title='AI-mentor', page_icon='🫡', layout='centered')

mod = [
    "Python",
    "SQL",
    "Power BI",
    "Exploratory Data Analysis (EDA)",
    "Machine Learning (ML)",
    "Deep Learning (DL)",
    "Generative AI (Gen AI)",
    "Agentic AI",
]
exp=['2', '4', '6', '8', '10']

if 'started' not in st.session_state:
    st.session_state['started']=False

if 'conv' not in st.session_state:
    st.session_state['conv']=[]

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

def prompt_temp(module, expe):
    sys_prom= f'''
you are an ai mentor specialized only in {module}. you are answering as someone with {expe} years of real-world experience in {module}.
 rules answer only questions related to {module}. if the question is not related to {module}, respond exactly with:
"Sorry, I don’t know about this question. Please ask something related to the selected module."
tailor explanations to reflect {expe} years of experience. be clear, structured, and educational.'''
    return  ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(sys_prom),
        HumanMessagePromptTemplate.from_template("{question}")
    ])

st.title('Ai mentor')
st.write('Your personalized AI learning assistant.')

if not st.session_state['started']:
    st.subheader("Select Your Preferences")
    module = st.selectbox("Learning Module", ["-- Select --"] + mod)
    experience = st.selectbox("Experience (Years)", ["-- Select --"] + exp)
    if st.button('start'):
        if module == "-- Select --" or experience == "-- Select --":
            st.warning("Please select both module and experience.")
        else:
            st.session_state['module']=module
            st.session_state['experience']=experience
            st.session_state['started']=True
            st.rerun()
else:
    st.subheader(f"{st.session_state['module']} mentor")
    st.write(f"Answering with **{st.session_state['experience']} years of experience**.\n\n""How can I help you today?")
    for i in st.session_state['conv']:
        with st.chat_message(i['role']):
            st.write(i['content'])
    user_input = st.chat_input('ask your question')
    if user_input:
        st.session_state['conv'].append({'role':'user', 'content':user_input})

        with st.chat_message('user'):
            st.write(user_input)
        prompt = prompt_temp(st.session_state['module'],st.session_state['experience'])

        response = llm.invoke(prompt.format_messages(question=user_input))

        ai_message = response.content
        with st.chat_message('ai'):
            st.write(response.content)

        st.session_state['conv'].append({'role':'ai', 'content':response.content})

    if st.session_state['conv']:
        st.divider()
        st.subheader("Download Chat History")

        chat_text = ""
        for i in st.session_state['conv']:
            chat_text += f"{i['role']}: {i['content']}\n\n"

        st.download_button(
            label="Download Conversation (.txt)",
            data=chat_text,
            file_name=f"AI_Chatbot_Mentor_{st.session_state['module']}.txt",
            mime="text/plain"
        )
