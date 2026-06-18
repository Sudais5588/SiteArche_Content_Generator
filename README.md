# AI-Powered Content Generator Agent

A professional AI-powered content generation web application built with **Python** and **Streamlit**.

This project allows users to enter a topic or keyword, fetch relevant RSS/news sources, and generate structured SEO-friendly content. The generated content can be previewed inside the app and exported as **Markdown** or **HTML**, making it ready for blogs, websites, LinkedIn articles, marketing pages, and publishing platforms.

## Live Demo

Try the deployed app here:

https://sitearche-ai-content-generator.streamlit.app/

## Project Overview

The **AI-Powered Content Generator Agent** is designed to simplify the process of creating high-quality written content. Instead of manually searching for information and writing from scratch, users can enter a topic, fetch live RSS/news sources, customize the content settings, and generate a polished article or post.

The app combines live source fetching, AI-powered writing, SEO-focused structure, Markdown preview, HTML export, and a professional Streamlit interface.

This project was created as part of a hackathon challenge focused on building useful AI-powered tools.

## Problem It Solves

Creating good content usually requires time, research, writing skills, SEO knowledge, and formatting effort. Students, creators, marketers, bloggers, and small businesses often need structured content quickly.

This app solves that problem by providing a simple workflow:

1. Enter a topic or keyword.
2. Fetch relevant RSS/news sources.
3. Generate structured content.
4. Preview the output.
5. Export it for publishing.

## Key Features

* Live RSS/news source fetching
* AI-powered content generation
* SEO-friendly article structure
* Blog post generation
* SEO article generation
* LinkedIn article generation
* Marketing copy generation
* Product article generation
* Educational guide generation
* Target audience selection
* Writing tone customization
* Content goal selection
* Expected length selection
* Markdown preview
* Raw Markdown view
* Markdown download
* HTML download
* Professional dark UI with gradient styling
* Safe demo mode if API key or quota is unavailable
* Streamlit Community Cloud deployment ready

## How It Works

1. The user enters a topic or keyword.
2. The app fetches relevant RSS/news articles.
3. The fetched data is cleaned and prepared as research context.
4. The user selects content settings such as content type, audience, tone, goal, and length.
5. The AI model generates structured content based on the topic and research context.
6. The user previews the generated content.
7. The final output can be downloaded as Markdown or HTML.

## Tech Stack

* Python
* Streamlit
* OpenAI API
* RSS Feeds
* Feedparser
* Requests
* Python Dotenv
* HTML/CSS for custom UI styling
* Streamlit Community Cloud for deployment

## Project Structure

```text
SiteArche_Content_Generator/
│
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
│
└── .streamlit/
    └── config.toml
```

## Installation and Local Setup

Clone the repository:

```bash
git clone https://github.com/Sudais5588/SiteArche_Content_Generator.git
cd SiteArche_Content_Generator
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

For Windows PowerShell:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
python -m streamlit run app.py
```

The app will open in your browser at:

```text
http://localhost:8501
```

## Environment Variables

Create a `.env` file in the project folder and add:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4.1-mini
```

Important: Do not upload your `.env` file to GitHub.

The `.gitignore` file should include:

```gitignore
.env
.venv/
__pycache__/
generated_outputs/
*.pyc
```

## Deployment

This project is deployed using **Streamlit Community Cloud**.

Deployment settings:

```text
Repository: Sudais5588/SiteArche_Content_Generator
Branch: main
Main file path: app.py
```

For Streamlit deployment, API keys should be added through **Streamlit Secrets**, not inside GitHub files.

Example Streamlit Secrets:

```toml
OPENAI_API_KEY = "your_api_key_here"
OPENAI_MODEL = "gpt-4.1-mini"
```

## Safe Demo Mode

If the OpenAI API key is missing, invalid, or quota is unavailable, the app automatically switches to safe demo mode instead of crashing. This makes the app more reliable for testing, live demos, and hackathon judging.

## Use Cases

This app can be used for:

* Blog writing
* SEO article generation
* LinkedIn content writing
* Marketing copy generation
* Product article creation
* Educational guide writing
* Research-based content drafting
* Student projects
* Hackathon demonstrations
* Content creation workflow automation

## Future Improvements

Possible future improvements include:

* Adding more RSS/news sources
* Adding Google Search integration
* Adding PDF export
* Adding plagiarism checking
* Adding image generation for blog thumbnails
* Adding user login system
* Saving content history
* Adding multiple language support
* Adding direct publishing to WordPress or Medium
* Adding analytics for generated content

## Author

**Muhammad Sudais**

## License

This project is created for learning, portfolio, and hackathon demonstration purposes.
