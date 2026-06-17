# AI-Powered Content Generator Agent

A professional AI-powered content generation tool built with Streamlit.

This app takes a topic or keyword, fetches live RSS/news sources, and generates structured SEO-friendly content that can be exported as Markdown or HTML.

## Features

* Live RSS/news source fetching
* AI-based content generation
* SEO-friendly article structure
* Multiple content types
* Audience, tone, and length customization
* Markdown and HTML export
* Professional dark UI
* Safe demo mode if API quota is unavailable

## Tech Stack

* Python
* Streamlit
* OpenAI API
* RSS Feeds
* Feedparser
* Requests
* Python Dotenv

## How to Run Locally

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

## Environment Variables

Create a `.env` file in the project folder and add:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4.1-mini
```

Do not upload your `.env` file to GitHub.

## Project Purpose

This project was created for a hackathon task where the goal was to build an AI-powered content generator that can research a topic and generate useful content for blogs, SEO, and social media.

## Author

Muhammad Sudais
