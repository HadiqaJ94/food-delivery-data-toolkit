# Group 3: Hadiqa JAVAID, Yu Tung CHENG, Nicholas DOLLET, Nayé KANOUTE 

# Install the libraries "langchain-huggingface & sentence-transformers" 
# turn text into numbers locally
# langchain-chroma as the database tool


import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma


# Configuration - the source from the plain text of othello & the database folder
SOURCE_FILE = "othello.txt"
DB_FOLDER = "./chroma_db"


def load_document(file_path):
   """
   Step 1:
   Read the book from the hard drive, if exists, load the text, if not raise error
   """
   if not os.path.exists(file_path):
       raise FileNotFoundError(f"{file_path} does not exist.")
      
   # 'utf-8' is crucial for reading books with special characters
   loader = TextLoader(file_path, encoding='utf-8')
   return loader.load()

def split_documents(documents):
   """
   Step2:
   Split the book into chunks
   Chunk size is 500; The last 200 characters will be repeated in the beginning of second piece
   """
   text_splitter = RecursiveCharacterTextSplitter(
       chunk_size=1000,
       chunk_overlap=200
   )
   return text_splitter.split_documents(documents)


def create_vector_db(chunks):
   """
   Step3:
   Use an embedding model to convert chunks into vectors
   & save them to ChromaDB
  
   chunks (list): List of text chunks
   """
   print("Generating embeddings...")
  
   # Prepare embedding model - use 'all-MiniLM-L6-v2' (free & offline)
   embedding_model = HuggingFaceEmbeddings(
       model_name="sentence-transformers/all-MiniLM-L6-v2"
   )
  
   # An embedding model calculate numbers for each chunk
   # Create a database on the computer / Save everything to directory (DB_FOLDER)
   Chroma.from_documents(
       documents=chunks,
       embedding=embedding_model,
       persist_directory=DB_FOLDER
   )
   print(f"Database successfully created in {DB_FOLDER}")

if __name__ == "__main__":
   # Main execution flow
   try:
       print(f"Processing {SOURCE_FILE}...")
       docs = load_document(SOURCE_FILE)
      
       chunks = split_documents(docs)
       print(f"Split book into {len(chunks)} chunks.")
      
       create_vector_db(chunks)
      
   except Exception as e:
       print(f"An error occurred: {e}")
