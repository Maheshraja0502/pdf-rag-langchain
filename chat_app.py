from langchain_community.vectorstores import Chroma
# from langchain_chroma import Chroma 

from langchain_nvidia_ai_endpoints import NVIDIAEmbeddings

from langchain_community.document_loaders.pdf import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts  import ChatPromptTemplate
from openai import OpenAI
from dotenv import load_dotenv
import os
import time
import requests
import json
from robyn import Robyn,  ALLOW_CORS
from chat_prompt import prompt_template


app = Robyn(__file__)
ALLOW_CORS(app, origins=["*"])

# Load environment variables
try:
    load_dotenv()
    AZURE_API_KEY = os.getenv("AZURE_API_KEY")
    NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
    if not all([AZURE_API_KEY, NVIDIA_API_KEY]):
        raise ValueError("Missing required API keys in environment variables") 
except Exception as e:
    raise RuntimeError(f"Error loading environment variables: {str(e)}")

# Initialize OpenAI client
try:
    client = OpenAI(
        base_url = "https://integrate.api.nvidia.com/v1",
        api_key=NVIDIA_API_KEY
    )
except Exception as e:
    raise RuntimeError(f"Error initializing OpenAI client: {str(e)}")




# Initialize NVIDIA embeddings and Chroma database
def initialize_vector_store(data_dir="pdf", persist_directory="pdf_chroma_db"):
    try:
        if os.path.exists(persist_directory):
            vector_store = Chroma(
                persist_directory=persist_directory,
                embedding_function=NVIDIAEmbeddings()
            )
        else:
            loader = PyPDFDirectoryLoader(data_dir)
            documents = loader.load()
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=250, chunk_overlap=25)
            texts = text_splitter.split_documents(documents)
            nvidia_embedding = NVIDIAEmbeddings()
            vector_store = Chroma.from_documents(
                documents=texts,
                embedding=nvidia_embedding,
                persist_directory=persist_directory
            )
            vector_store.persist()
        return vector_store
    except Exception as e:
        raise RuntimeError(f"Error initializing vector store: {str(e)}")

def format_chat_history(messages):
    """Format chat history for the prompt""" 
    try:
        formatted_history = ""
        for msg in messages:
            formatted_history += f"Human: {msg['user']}\nAssistant: {msg['assistant']}\n"
        return formatted_history
    except Exception as e:
        return "Error retrieving chat history."


# Load or create vector store
try:
    vector_store = initialize_vector_store()
except Exception as e:
    raise RuntimeError(f"Failed to initialize vector store: {str(e)}")


# Global dictionary to store user-specific chat histories
# store chat histories for each user
USER_CHAT_HISTORIES = {}


def chat_with_pdf(user_id, question, vector_store):
    """Answer questions strictly based on PDF context while maintaining chat history."""
    start_time = time.time()
    
    # Perform similarity search to retrieve the relevant context
    context_result = vector_store.similarity_search(question, k=5)
    context_text = "\n".join([doc.page_content for doc in context_result])
    
    # Retrieve or initialize user-specific chat history and memory
    if user_id not in USER_CHAT_HISTORIES:
        USER_CHAT_HISTORIES[user_id] = []
    
    # Load previous chat history for this user
    chat_history = format_chat_history(USER_CHAT_HISTORIES[user_id])
    print(f"Chat Hisotry: {chat_history}")
    
    # Format the prompt
    prompt = prompt_template.format(
        
        context=context_text, 
        chat_history=chat_history, 
        input=question)

    # Make API request to Azure LLM
    try:
        response = requests.post(
            url="https://Mistral-Nemo-Staging.eastus.models.ai.azure.com/v1/chat/completions",
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {AZURE_API_KEY}"},
            json={"messages": [{"role": "user", "content": prompt}]},
            timeout=120
        )
        response.raise_for_status()
        model_response = response.json()['choices'][0]['message']['content']
    except requests.RequestException as e:
        model_response = f"Error fetching response: {str(e)}"

    end_time = time.time() - start_time
    
    # Save chat context for this user
    USER_CHAT_HISTORIES[user_id].append({
        "user": question,
        "assistant": model_response
    })
    print(f"User Chat History: {USER_CHAT_HISTORIES}")
    print(f"Processing time: {end_time:.2f} seconds")

    # return model_response.strip()
    return model_response

# Home page check endpoint
@app.get("/")
def home(request):
    return "Home Page"

# Clear history for a specific user
@app.post("/clear")
def clear_history(request):
    try:
        user_data = json.loads(request.body)
        user_id = user_data.get("user_id")
        
        if not user_id:
            return json.dumps({"error": "User ID is required"})
        # Clear user-specific chat history and memory
        if user_id in USER_CHAT_HISTORIES:
            del USER_CHAT_HISTORIES[user_id]    
        return json.dumps({"message": f"Chat history cleared for user {user_id}"})
    except json.JSONDecodeError:
        return json.dumps({"error": "Invalid JSON format"})

# Chat with PDF endpoint
@app.post("/chat")
def chat(request):
    try:
        input_q = json.loads(request.body)
        question = input_q.get("question", "No question provided")
        user_id = input_q.get("user_id", "default_user")
        print(f"POST Request received with question: {question} for user: {user_id}")

        res = chat_with_pdf(
            user_id=user_id, 
            question=question, 
            vector_store=vector_store, 
        )
        # return json.dumps({"response": res, "user_id": user_id})
        return json.dumps({"response": res})
    except Exception as e:
        return json.dumps({"error": str(e)})

if __name__ == "__main__":
    app.start(host='127.0.0.1', port=8000)