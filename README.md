# AI-Powered Content Generator Agent

A professional Streamlit app that takes a topic, fetches RSS/news sources, and generates SEO-friendly content using AI.

## Features

- RSS/news source fetching
- AI content generation
- Markdown and HTML export
- Professional dark UI
- Safe demo mode if API quota is unavailable

## Tech Stack

- Python
- Streamlit
- OpenAI API
- Requests
- Feedparser
- Python Dotenv

## How to Run

```bash
pip install -r requirements.txt
python -m streamlit run app.py

```

## Environment Variables

Create a `.env` file and add:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4.1-mini
```

Do not upload `.env` to GitHub.

## Author

Muhammad Sudais