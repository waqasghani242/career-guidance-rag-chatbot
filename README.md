# Career Guidance Chatbot (RAG)

## Demo
![Data Scientist](screenshots/data-scientist.png)
![Web Developer](screenshots/web-developer.png)
![Salary](screenshots/salary.png)
![Out of scope question](screenshots/out-of-scope.png)

A Retrieval-Augmented Generation (RAG) chatbot that answers questions about tech careers using official job-profile pages. It only answers from the documents it retrieves, and says so when it does not have enough information.

## How it works

1. **Load**: PDF pages are read with `pypdf`.
2. **Chunk**: text is split into 800-character chunks with 150 characters of overlap.
3. **Embed and store**: chunks are embedded (Chroma's default `all-MiniLM-L6-v2` model) and stored in a local Chroma database.
4. **Retrieve**: for each question, the 4 most similar chunks are fetched.
5. **Generate**: the chunks and the question are sent to an LLM on Groq (`openai/gpt-oss-120b`), which is told to answer only from the given context.
6. **Cite**: the source files are shown under each answer. If the model says it lacks information, no sources are shown.

## Tech stack

Python, Streamlit, ChromaDB, Groq API, pypdf

## Data

Five pages from the U.S. Bureau of Labor Statistics Occupational Outlook Handbook: Data Scientists, Software Developers, Computer Programmers, Computer and Information Research Scientists, and Information Security Analysts. The PDFs are not included in this repository. Please check the BLS website terms before reusing the content.

## Setup

```bash
git clone <this-repo-url>
cd <repo-folder>
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

1. Create a free API key at console.groq.com.
2. Create a file named `.env` and add one line: `GROQ_API_KEY=your_key_here`
3. Create a folder named `data` and save the BLS pages above as PDFs inside it (browser: Print, then Save as PDF).
4. Build the database (the first run downloads a small embedding model):

```bash
python build_db.py
```

5. Run the app:

```bash
python -m streamlit run app.py
```

## Example questions

- What does a software developer do?
- What education do I need to become a data scientist?
- How much do software developers earn? (answers from the U.S. data)
- What is the best pizza in Islamabad? (the bot should say it does not have enough information)

## Limitations

- Only 5 documents, so coverage is narrow.
- Salary and outlook figures are for the United States.
- English questions work best.
- No formal evaluation set yet.

## Planned improvements

- Add more career sources, including Pakistan-specific guidance.
- Support Roman Urdu and Urdu questions.
- Build a test set of questions and measure answer quality.
- Deploy a public demo.