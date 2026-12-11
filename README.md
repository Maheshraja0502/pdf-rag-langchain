# PDF RAG Chatbot using LangChain, NVIDIA Embeddings & ChromaDB

A Python-based **Retrieval-Augmented Generation (RAG) chatbot** that allows users to ask questions about PDF documents and receive context-based answers. The application uses LangChain for document processing, NVIDIA Embeddings for semantic search, and ChromaDB for vector storage.

## 🚀 Features

- **PDF Document Loading:** Load and process multiple PDF documents from a directory.
- **Text Splitting:** Split PDF content into smaller chunks using RecursiveCharacterTextSplitter.
- **NVIDIA Embeddings:** Generate vector embeddings using NVIDIA's embedding models.
- **Vector Database:** Store and retrieve document embeddings using ChromaDB.
- **Semantic Search:** Retrieve the top 5 relevant document chunks for each question.
- **Context-Based Answers:** Generate responses using retrieved PDF content.
- **Chat History:** Maintain separate conversation histories for individual users.
- **Clear Chat History:** Clear the conversation history for a specific user.
- **REST API:** Provide chatbot functionality through Robyn API endpoints.
- **Environment Variables:** Store API credentials securely using a `.env` file.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| LangChain | Document processing and RAG pipeline |
| NVIDIA Embeddings | Text embedding generation |
| ChromaDB | Vector database |
| Robyn | REST API framework |
| NVIDIA API | LLM integration |
| PyPDFDirectoryLoader | PDF document loading |
| RecursiveCharacterTextSplitter | Text chunking |
| Requests | API communication |
| python-dotenv | Environment variable management |

## 📂 Project Structure

```text
pdf-rag-chatbot/
│
├── pdf/
│   └── Add your PDF documents here
│
├── pdf_chroma_db/
│   └── ChromaDB vector storage (generated automatically)
│
├── main.py
├── chat_prompt.py
├── requirements.txt
├── .env
├── .env.example
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/pdf-rag-chatbot.git
```

```bash
cd pdf-rag-chatbot
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
NVIDIA_API_KEY=your_nvidia_api_key
AZURE_API_KEY=your_azure_api_key
```

Replace the placeholder values with your actual API credentials.

**Note:** Never upload your `.env` file or API keys to GitHub.

### 5. Add PDF Documents

Place your PDF files inside the `pdf/` directory.

The application processes the documents and stores their embeddings in the `pdf_chroma_db/` directory.

### 6. Run the Application

```bash
python main.py
```

The application starts at:

```text
http://127.0.0.1:8000
```

## 🔗 API Endpoints

### 1. Home Endpoint

**GET /**

Checks whether the application is running.

Example response:

```text
Home Page
```

### 2. Chat with PDF

**POST /chat**

Ask questions about the uploaded PDF documents.

Request:

```json
{
    "user_id": "user123",
    "question": "What is the main topic of the document?"
}
```

Example response:

```json
{
    "response": "The document explains..."
}
```

### 3. Clear Chat History

**POST /clear**

Clears the conversation history for a specific user.

Request:

```json
{
    "user_id": "user123"
}
```

Example response:

```json
{
    "message": "Chat history cleared for user user123"
}
```

## 🔄 RAG Workflow

1. Load PDF documents from the `pdf/` directory.
2. Split the documents into smaller text chunks.
3. Generate embeddings using NVIDIA Embeddings.
4. Store document vectors in ChromaDB.
5. Receive a question through the `/chat` API.
6. Perform semantic similarity search to retrieve the top 5 relevant chunks.
7. Combine retrieved context, previous chat history, and the user's question into a prompt.
8. Send the prompt to the configured LLM API.
9. Return the generated response to the user.
10. Maintain user-specific chat history for follow-up questions.

## 🔐 Security

- API credentials are managed through environment variables.
- `.env` files are excluded from Git using `.gitignore`.
- Avoid committing API keys, passwords, or confidential PDF documents.
- Use authentication and authorization before exposing the API publicly.

## 👨‍💻 Author

**Mahesh Raja M**

Generative AI Developer | Python Developer | LLM & RAG Applications

