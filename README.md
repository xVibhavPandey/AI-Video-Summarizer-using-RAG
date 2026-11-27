# 🎙️ AI Meeting Assistant – RAG Based

An AI-powered meeting assistant that converts meeting recordings into structured notes and allows users to ask questions about the meeting using Retrieval-Augmented Generation (RAG).

## 1. Project Overview

**Input:**
- YouTube video URL
- Uploaded audio/video file

**Output:**
- Complete meeting transcript
- AI-generated meeting title
- Meeting summary
- Action items with owners and deadlines (if mentioned)
- Key decisions
- Unresolved questions
- Interactive chat with the meeting transcript
- Downloadable Markdown report

## 2. Key Features

| Feature | Description |
|---|---|
| Audio Processing | Downloads, converts and splits audio into chunks |
| Transcription | Uses Whisper or Sarvam AI based on language selection |
| Summarization | Generates a concise meeting summary |
| Title Generation | Creates a professional meeting title |
| Action Item Extraction | Identifies tasks, owners and deadlines |
| Decision Extraction | Identifies important decisions |
| Question Extraction | Identifies unresolved questions |
| RAG Chatbot | Answers questions using meeting transcript context |
| Report Generation | Downloads all meeting results in Markdown format |

## 3. System Architecture

The project follows the workflow below:

```mermaid
flowchart TD
    A([User]) --> B{Input Source}
    B --> C[YouTube URL]
    B --> D[Upload Audio / Video]
    C --> E[Audio Processor]
    D --> E
    E --> F[Audio Conversion]
    F --> G[Audio Chunking]
    G --> H{Language Selection}
    H -->|English| I[Whisper]
    H -->|Hinglish| J[Sarvam AI]
    I --> K[Complete Transcript]
    J --> K
    K --> L[Summarization]
    K --> M[Information Extraction]
    K --> N[RAG Pipeline]
    L --> O[Streamlit Interface]
    M --> O
    N --> O
    O --> P[Meeting Report and Chat]
```

## 4. Module-wise Explanation

### A. Audio Processing – `audio_processor.py`

**Purpose:** Prepare audio for transcription.

**Steps:**
1. Accepts YouTube URL or local audio/video file.
2. Downloads audio using `yt-dlp` for YouTube input.
3. Converts uploaded files into WAV format.
4. Standardizes audio to:
   - Mono channel
   - 16 kHz sample rate
5. Splits audio into 10-minute chunks.
6. Passes chunks to the transcription module.

### B. Speech Transcription – `transcriber.py`

**Purpose:** Convert audio into text.

**Two transcription approaches:**

- **English – OpenAI Whisper**
  - Loads the selected Whisper model.
  - Transcribes each audio chunk locally.
  - Combines the generated text.

- **Hinglish – Sarvam AI**
  - Splits audio chunks into 25-second pieces.
  - Sends pieces to the Sarvam Speech-to-Text Translate API.
  - Generates English-translated transcripts.
  - Combines the results.

### C. Meeting Summarization – `summarize.py`

**Purpose:** Generate structured meeting summaries.

**Workflow:**
1. Receives the complete transcript.
2. Splits it into smaller text chunks.
3. Generates individual summaries using NVIDIA Nemotron.
4. Combines the partial summaries.
5. Generates a final professional summary.
6. Creates a meeting title (maximum 8 words).

**Approach:** Map-Reduce Summarization.

### D. Information Extraction – `extractor.py`

**Purpose:** Extract important meeting information.

Three separate extraction functions are used:

- **Action Items**
  - Task description
  - Responsible person
  - Deadline (if mentioned)

- **Key Decisions**
  - Important decisions made during the meeting.

- **Open Questions**
  - Unresolved topics.
  - Questions requiring follow-up.

### E. Vector Database – `vector_store.py`

**Purpose:** Store meeting transcript information for semantic retrieval.

**Workflow:**
1. Receives the complete transcript.
2. Splits it into smaller chunks.
3. Uses `all-MiniLM-L6-v2` to generate embeddings.
4. Stores the embedded documents in ChromaDB.
5. Creates a similarity-based retriever.

**Configuration:**
- Chunk Size: 500 characters
- Chunk Overlap: 50 characters
- Embedding Model: all-MiniLM-L6-v2
- Vector Database: ChromaDB

### F. RAG Engine – `rag_engine.py`

**Purpose:** Answer user questions using meeting context.

**Workflow:**
1. Receives a question from the user.
2. Converts the question into a retrieval request.
3. Retrieves the 4 most relevant transcript chunks.
4. Passes retrieved context and the question to NVIDIA Nemotron.
5. Generates a concise answer.
6. Displays the answer in the Streamlit chat interface.

**Important:** The LLM is instructed to answer only using the retrieved meeting transcript context. If information is unavailable, it responds:

"I could not find this information in the meeting transcript."

### G. Main Application – `main.py`

**Purpose:** Connect all modules and provide the user interface.

**Responsibilities:**
1. Provides YouTube URL and file upload options.
2. Allows English and Hinglish selection.
3. Executes the complete processing pipeline.
4. Displays processing status.
5. Presents results in separate tabs.
6. Provides an interactive meeting chatbot.
7. Generates a downloadable Markdown report.

## 5. RAG Architecture

The question-answering component follows this pipeline:

```mermaid
flowchart TD
    A[Meeting Transcript] --> B[Text Splitting]
    B --> C[Embedding Generation]
    C --> D[(ChromaDB)]
    E[User Question] --> F[Similarity Search]
    D --> F
    F --> G[Retrieve Top 4 Chunks]
    G --> H[Context + Question]
    H --> I[NVIDIA Nemotron LLM]
    I --> J[Generated Answer]
    J --> K[Streamlit Chat Interface]
```

**Main Components:**

- **Document:** Meeting transcript.
- **Text Splitter:** RecursiveCharacterTextSplitter.
- **Embeddings:** Hugging Face Sentence Transformers.
- **Vector Store:** ChromaDB.
- **Retriever:** Similarity search (Top 4 results).
- **LLM:** NVIDIA Nemotron.
- **Framework:** LangChain.

## 6. Technology Stack

| Technology | Usage |
|---|---|
| Python | Backend development |
| Streamlit | Frontend interface |
| LangChain | LLM chains and RAG pipeline |
| NVIDIA Nemotron | Summarization, extraction and question answering |
| OpenAI Whisper | English transcription |
| Sarvam AI | Hinglish transcription and translation |
| ChromaDB | Vector storage |
| Hugging Face | Text embeddings |
| yt-dlp | YouTube audio downloading |
| FFmpeg | Audio processing |

## 7. Project Structure

```text
VideoAssistant/
│
├── core/
│   ├── transcriber.py
│   ├── summarize.py
│   ├── extractor.py
│   ├── rag_engine.py
│   └── vector_store.py
│
├── utils/
│   └── audio_processor.py
│
├── downloads/
├── vector_db/
│
├── main.py
├── .env
├── requirements.txt
└── README.md
```

## 8. Installation and Execution

**Step 1: Clone the repository**

```bash
git clone https://github.com/username/repository-name.git
cd repository-name
```

**Step 2: Create a virtual environment**

```bash
python -m venv myvenv
```

Activate it on Windows:

```powershell
.\myvenv\Scripts\activate
```

**Step 3: Install dependencies**

```bash
pip install -r requirements.txt
```

**Step 4: Configure API keys**

Create a `.env` file in the root directory:

```env
NVIDIA_API_KEY=your_nvidia_api_key
SARVAM_API_KEY=your_sarvam_api_key

WHISPER_MODEL=small
SARVAM_STT_MODEL=saaras:v2.5
```

**Step 5: Install FFmpeg**

Install FFmpeg and ensure `ffmpeg` and `ffprobe` are accessible through your system PATH.

**Step 6: Run the application**

```bash
streamlit run main.py
```

## 9. Application Workflow

1. Launch the Streamlit application.
2. Select YouTube URL or Upload File.
3. Provide the recording.
4. Select English or Hinglish.
5. Click Analyze.
6. Wait for transcription and analysis.
7. Explore the generated results:
   - Summary
   - Action Items
   - Key Decisions
   - Open Questions
   - Full Transcript
8. Ask questions using the meeting chatbot.
9. Download the complete meeting report.

## 10. Future Enhancements

- Speaker identification and diarization.
- Timestamp-based transcript navigation.
- Support for additional languages.
- Export reports in PDF and DOCX formats.
- Improved meeting analytics and insights.

---

**Developed as an AI-powered meeting analysis and question-answering system using Speech Recognition, Large Language Models, and Retrieval-Augmented Generation.**
