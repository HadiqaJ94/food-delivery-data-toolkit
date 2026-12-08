- Set up in the terminal (ensure installing the libraries in the same environment)
  - Create the environment:
    /usr/bin/python3 -m venv othello_env
  - Activate:
    source othello_env/bin/activate
  - Create the requirements.txt(you need to create the requirements.txt first the libraries we used, including streamlit): pip install -r requirements.txt

- Start the AI Server (LM Studio)
  - Open and install LM Studio.
  - download a model Ministral-3B
  - Click the Local Server tab / Click the green Start Server button.
  - Copy the server URL

- Build the Database (Ingestion)
  - Create othello.txt (copy paste to the file)
  - On terminal to “read” the book in othello.txt / embedding model will convert chunks into vectors and store them into folder/ terminal command: python ingest.py

- Run the app on terminal: streamlit run main_app.py

—

- for the two options: choosing hugging face for the sentence transformers

- API Preference documentation for setting the main_app.py:
  - https://docs.streamlit.io/develop/api-reference
  - st.set_page_config: Sets the title of the browser tab
  - st.chat_input & st.chat_message: These create the chat interface (the text box and the bubbles)
  - st.session_state: chat history

- LangChain - the AI Framework that connect the database, the AI model and the App

- Lm studio - download mistralai/ministral-3-3b

https://reference.langchain.com/python/langchain/langchain/

https://docs.langchain.com/oss/python/integrations/chat/openai