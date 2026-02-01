import streamlit as st


from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from langchain.chains import RetrievalQA


# Page Configuration - tab title and layout
st.set_page_config(page_title="Othello AI", layout="wide")


def get_vectorstore():
   """
   Connects to the existing Chroma database (created in ingest.py)
   Returns the vector store object: the embedding model converts chunk into vectors
   """


   # model should be same in ingest.py
   embedding_func = HuggingFaceEmbeddings(
       model_name="sentence-transformers/all-MiniLM-L6-v2"
   )
  
   # Load from the folder created in ingest.py
   return Chroma(
       persist_directory="./chroma_db",
       embedding_function=embedding_func
   )


def get_qa_chain(vectorstore, model_name, temp):
   """
   Create the Retrieval-Augmented Generation (RAG) chain.
   Connect to LM Studio via localhost (where the AI model is loaded)
   """
   # Connect to LM studio and run locally
   llm = ChatOpenAI(
       base_url="http://localhost:1234/v1", # address for the local server
       api_key="lm-studio", # dummy password
       model=model_name, # chosen model - mistralai/ministral-3-3b
       temperature=temp # how creative the AI should be: from 0.0 - 1.0
   )


   # Create the Chain:
   # 1. Searches the book (retriever)
   # 2. Sends found text + question to the LLM
   # 3. Returns the answer & the source text -- cite the sources


   return RetrievalQA.from_chain_type(
       llm=llm,
       chain_type="stuff", # stuff: put all found text into one prompt
       retriever=vectorstore.as_retriever(search_kwargs={"k": 3}), # bring the top 3 relevant paragraphs
       return_source_documents=True #cite the sources
   )


def render_sidebar():
   """
   Renders the sidebar widgets.
   Returns the user settings.
   """
   st.sidebar.header("Configuration")
  
   # Widget 1: Page Navigation
   page = st.sidebar.radio("Navigation", ["Home", "Chatbot"])
  
   # Widget 2: Model Selection (Visual use only / we use LM Studio)
   model = st.sidebar.selectbox("Model", ["ministral-3b"])
  
   # Widget 3: Creativity Slider - the temperature settings of how creative the AI should be
   temp = st.sidebar.slider("Temperature (Creativity)", 0.0, 1.0, 0.7)
  
   return page, model, temp


def render_homepage():
   """
   Renders the homepage content, including title, image and the markdown
   """
   st.title(" Othello Expert System")
   st.image("https://www.gutenberg.org/cache/epub/2267/pg2267.cover.medium.jpg", width=300)
   st.markdown("""
   ### Welcome!
   This AI tool allows you to ask questions about Shakespeare's *Othello*.
  
   **How to use:**
   1. Ensure LM Studio server is running.
   2. Go to the **Chatbot** page in the sidebar.
   3. Ask any questions you have regarding this book!
   """)


def handle_chat_input():
   """
   Captures user input and updates history.
  
   """


   # st.chat_input creates the text box at the bottom
   if prompt := st.chat_input("Ask something about Othello..."):
       # If user types something, save it to memory (session_state)
       st.session_state.messages.append({"role": "user", "content": prompt})
       return prompt
   return None


def display_chat_history():
   """
   Renders previous messages on the screen.
   Re-draws the chat bubbles every time the app updates. Otherwise the old messages will disappear
  
   """
   for message in st.session_state.messages:
       with st.chat_message(message["role"]):
           st.markdown(message["content"])


def generate_response(prompt, qa_chain):
   """
   Generates AI response and displays sources.
   This handles the logic for RAG: get the answers, show it and cites the sources
   """
   # Display user's message immediately
   with st.chat_message("user"):
       st.markdown(prompt)


   # Generate and display assistant response
   with st.chat_message("assistant"):
       response = qa_chain.invoke({"query": prompt})
       st.markdown(response["result"])
      
       # Grading Requirement: Cite Sources
       with st.expander("view Source Text"):
           for doc in response["source_documents"]:
               st.caption(f"...{doc.page_content[:200]}...")
      
       # Save to history
       st.session_state.messages.append(
           {"role": "assistant", "content": response["result"]}
       )


def main_app():
   """Main application flow."""
   # Initialize chat history - if it's first time running
   if "messages" not in st.session_state:
       st.session_state.messages = []


   # Draw the sidebars and get the settings
   page, model_name, temp = render_sidebar()


   # Routing: homepage / Chat
   if page == "Home":
       render_homepage()
   else:
       st.header("Chat with Othello AI")


       # Connect to database and and the chain
       db = get_vectorstore()
       qa_chain = get_qa_chain(db, model_name, temp)
      
       # show old messages
       display_chat_history()
      
       # wait for new inputs
       prompt = handle_chat_input()
       if prompt:
           generate_response(prompt, qa_chain)


if __name__ == "__main__":
   main_app()
