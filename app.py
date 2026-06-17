import os
import re
import html
from datetime import datetime
from urllib.parse import quote_plus

import feedparser
import requests
import streamlit as st
from dotenv import load_dotenv

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


# =========================
# BASIC CONFIG
# =========================

load_dotenv()

APP_NAME = "AI Content Generator Agent"
OUTPUT_DIR = "generated_outputs"

os.makedirs(OUTPUT_DIR, exist_ok=True)

RSS_SOURCES = {
    "Google News": "https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en",
    "Bing News": "https://www.bing.com/news/search?q={query}&format=rss",
    "Medium": "https://medium.com/feed/tag/{tag}",
    "Dev.to": "https://dev.to/feed/tag/{tag}",
}


# =========================
# STREAMLIT PAGE CONFIG
# =========================

st.set_page_config(
    page_title=APP_NAME,
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================
# CUSTOM CSS
# =========================

def inject_css():
    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(124, 58, 237, 0.30), transparent 35%),
                radial-gradient(circle at top right, rgba(14, 165, 233, 0.22), transparent 35%),
                linear-gradient(135deg, #050816 0%, #0B1020 45%, #111827 100%);
            color: #F9FAFB;
        }

        header[data-testid="stHeader"] {
            background: transparent;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1250px;
        }

        .hero-card {
            padding: 38px;
            border-radius: 30px;
            background: linear-gradient(135deg, rgba(124, 58, 237, 0.35), rgba(14, 165, 233, 0.18));
            border: 1px solid rgba(255, 255, 255, 0.14);
            box-shadow: 0 22px 70px rgba(0, 0, 0, 0.40);
            margin-bottom: 28px;
        }

        .badge {
            display: inline-block;
            padding: 8px 14px;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.10);
            border: 1px solid rgba(255, 255, 255, 0.12);
            color: #CBD5E1;
            font-size: 14px;
            margin-bottom: 16px;
        }

        .hero-title {
            font-size: 48px;
            font-weight: 850;
            line-height: 1.1;
            color: #F9FAFB;
            margin-bottom: 14px;
        }

        .gradient-text {
            background: linear-gradient(90deg, #A78BFA, #38BDF8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .hero-subtitle {
            font-size: 18px;
            color: #CBD5E1;
            max-width: 900px;
            line-height: 1.7;
        }

        .feature-card {
            padding: 23px;
            border-radius: 24px;
            background: rgba(15, 23, 42, 0.78);
            border: 1px solid rgba(255, 255, 255, 0.10);
            box-shadow: 0 14px 38px rgba(0, 0, 0, 0.28);
            min-height: 152px;
        }

        .feature-icon {
            font-size: 30px;
            margin-bottom: 10px;
        }

        .feature-title {
            font-size: 18px;
            font-weight: 750;
            color: #F9FAFB;
            margin-bottom: 8px;
        }

        .feature-text {
            color: #CBD5E1;
            font-size: 14px;
            line-height: 1.6;
        }

        .section-title {
            font-size: 26px;
            font-weight: 800;
            color: #F9FAFB;
            margin-top: 28px;
            margin-bottom: 12px;
        }

        .small-muted {
            color: #94A3B8;
            font-size: 14px;
            margin-bottom: 16px;
        }

        .stTextInput input,
        .stTextArea textarea {
            border-radius: 16px;
            background-color: rgba(15, 23, 42, 0.85);
            border: 1px solid rgba(255, 255, 255, 0.12);
            color: #F9FAFB;
        }

        .stButton > button {
            border-radius: 16px;
            padding: 0.75rem 1rem;
            font-weight: 750;
            border: none;
            background: linear-gradient(90deg, #7C3AED, #0284C7);
            color: white;
            box-shadow: 0 12px 30px rgba(124, 58, 237, 0.35);
            transition: 0.25s ease;
        }

        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 16px 40px rgba(56, 189, 248, 0.35);
            color: white;
        }

        .stDownloadButton > button {
            border-radius: 16px;
            font-weight: 750;
            background: linear-gradient(90deg, #059669, #0EA5E9);
            color: white;
            border: none;
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #070B18 0%, #111827 100%);
            border-right: 1px solid rgba(255, 255, 255, 0.08);
        }

        div[data-testid="stExpander"] {
            border-radius: 18px;
            border: 1px solid rgba(255, 255, 255, 0.10);
            background: rgba(15, 23, 42, 0.70);
        }

        div[data-testid="stAlert"] {
            border-radius: 16px;
        }

        pre {
            border-radius: 18px !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


inject_css()


# =========================
# HELPER FUNCTIONS
# =========================

def get_api_key():
    """Get API key from Streamlit secrets first, then from .env."""
    try:
        key = st.secrets.get("OPENAI_API_KEY", "")
        if key:
            return key
    except Exception:
        pass

    return os.getenv("OPENAI_API_KEY", "")


def clean_text(text):
    """Remove HTML tags and extra spaces."""
    if not text:
        return ""

    text = re.sub(r"<.*?>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def slugify(text):
    """Create safe filename from text."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = text.strip("-")
    return text[:70] if text else "generated-content"


def make_tag(keyword):
    """Convert keyword into RSS tag for Dev.to and Medium."""
    tag = re.sub(r"[^a-zA-Z0-9]", "", keyword.lower())
    return tag[:30] if tag else "technology"


def fetch_rss_articles(keyword, max_articles=8):
    """Fetch articles from public RSS sources."""
    articles = []
    encoded_query = quote_plus(keyword)
    tag = make_tag(keyword)

    for source_name, source_url in RSS_SOURCES.items():
        try:
            url = source_url.format(query=encoded_query, tag=tag)

            response = requests.get(
                url,
                timeout=12,
                headers={
                    "User-Agent": "Mozilla/5.0 AI Content Generator Hackathon Project"
                },
            )
            response.raise_for_status()

            feed = feedparser.parse(response.text)

            for entry in feed.entries[:max_articles]:
                title = clean_text(entry.get("title", "Untitled"))
                summary = clean_text(entry.get("summary", entry.get("description", "")))
                link = entry.get("link", "")
                published = entry.get("published", entry.get("updated", "Unknown date"))

                if title and link:
                    articles.append(
                        {
                            "source": source_name,
                            "title": title,
                            "summary": summary,
                            "link": link,
                            "published": published,
                        }
                    )

        except Exception:
            continue

    unique_articles = []
    seen_links = set()

    for article in articles:
        if article["link"] not in seen_links:
            unique_articles.append(article)
            seen_links.add(article["link"])

    return unique_articles[:max_articles]


def build_research_context(articles):
    """Create context from fetched RSS articles."""
    if not articles:
        return "No live RSS sources found. Create useful content using general understanding."

    context = []

    for index, article in enumerate(articles, start=1):
        context.append(
            f"""
Source {index}
Title: {article["title"]}
Platform: {article["source"]}
Published: {article["published"]}
Summary: {article["summary"]}
URL: {article["link"]}
"""
        )

    return "\n".join(context)


def generate_demo_content(keyword, audience, tone, content_type):
    """Fallback content when API key is missing, invalid, or quota is finished."""
    today = datetime.now().strftime("%B %d, %Y")

    return f"""# {keyword}: A Practical Guide for {audience}

## Meta Description
A simple and useful guide about {keyword}, including key insights, benefits, practical tips, and future scope.

## Introduction
{keyword} is becoming an important topic in today’s digital world. Whether you are a student, beginner, creator, or professional, understanding this topic can help you make smarter decisions and create better results.

## Why {keyword} Matters
The importance of {keyword} is increasing because technology, automation, online platforms, and AI tools are changing the way people learn, work, and grow.

## Key Insights
- {keyword} can help people save time and improve productivity.
- It is useful for learning, content creation, research, and business growth.
- Beginners can start with simple tools and slowly move toward advanced usage.
- The future scope of this topic is strong because digital skills are becoming more valuable.

## Main Content
A strong understanding of {keyword} starts with basic research. First, identify the main problem you want to solve. Then explore reliable resources, examples, and tools related to the topic.

For {audience}, the best approach is to keep things simple. Instead of trying everything at once, focus on one useful use case. Practice it, test it, and improve it with feedback.

## Practical Tips
1. Start with one clear goal.
2. Use trusted sources for research.
3. Write content in simple and readable language.
4. Add real examples where possible.
5. Improve your output based on feedback.
6. Keep your content original and useful.

## Conclusion
{keyword} has strong value for {audience}. With the right strategy, it can be used for learning, productivity, content creation, and future career growth.

## Suggested Social Media Caption
Exploring {keyword} and how it can help {audience} learn, create, and grow in the digital world.

## Suggested Hashtags
#{slugify(keyword).replace("-", "")} #AI #ContentCreation #DigitalSkills #Technology #Learning #Productivity #Innovation

## Generated Details
- Content Type: {content_type}
- Audience: {audience}
- Tone: {tone}
- Date: {today}
- Mode: Safe demo mode
"""


def generate_ai_content(
    keyword,
    articles,
    audience,
    tone,
    content_type,
    content_goal,
    word_count,
    model_name,
):
    """Generate content using OpenAI. If error/quota occurs, return clean demo content."""
    api_key = get_api_key()

    if (
        not api_key
        or api_key.strip() == ""
        or api_key.strip() == "your_api_key_here"
        or api_key.strip() == "your_real_api_key_here"
        or OpenAI is None
    ):
        return generate_demo_content(keyword, audience, tone, content_type)

    research_context = build_research_context(articles)

    prompt = f"""
You are a professional SEO content strategist and AI content writer.

Create a high-quality {content_type} about:
"{keyword}"

Target audience:
{audience}

Tone:
{tone}

Content goal:
{content_goal}

Expected length:
{word_count}

Use the RSS research context below, but do not copy it word-for-word.
Create original, readable, polished content.

RSS research context:
{research_context}

Required output format in Markdown:

# SEO-Friendly Title

## Meta Description
Write one SEO meta description under 160 characters.

## Introduction
Write a clear and engaging introduction.

## Key Insights from Latest Sources
Summarize useful points from the RSS sources.

## Main Content
Write detailed content with proper headings, short paragraphs, and useful explanations.

## Practical Tips
Give actionable tips.

## Conclusion
Write a strong conclusion.

## Suggested Social Media Caption
Write one short caption suitable for LinkedIn or X.

## Suggested Hashtags
Give 8 relevant hashtags.

## Sources Used
List source titles with their URLs.
"""

    try:
        client = OpenAI(api_key=api_key)

        response = client.responses.create(
            model=model_name,
            instructions="You create professional, original, SEO-friendly content in clean Markdown.",
            input=prompt,
        )

        return response.output_text

    except Exception as error:
        error_text = str(error).lower()

        if (
            "insufficient_quota" in error_text
            or "exceeded your current quota" in error_text
            or "429" in error_text
            or "quota" in error_text
            or "billing" in error_text
            or "rate limit" in error_text
        ):
            return generate_demo_content(keyword, audience, tone, content_type)

        return generate_demo_content(keyword, audience, tone, content_type)


def markdown_to_html(markdown_text):
    """Convert simple Markdown into basic HTML."""
    escaped = html.escape(markdown_text)

    escaped = re.sub(r"^# (.*)$", r"<h1>\1</h1>", escaped, flags=re.MULTILINE)
    escaped = re.sub(r"^## (.*)$", r"<h2>\1</h2>", escaped, flags=re.MULTILINE)
    escaped = re.sub(r"^### (.*)$", r"<h3>\1</h3>", escaped, flags=re.MULTILINE)
    escaped = re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", escaped)

    blocks = escaped.split("\n\n")
    html_blocks = []

    for block in blocks:
        block = block.strip()

        if not block:
            continue

        if block.startswith("<h1>") or block.startswith("<h2>") or block.startswith("<h3>"):
            html_blocks.append(block)
        else:
            block = block.replace("\n", "<br>")
            html_blocks.append(f"<p>{block}</p>")

    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Generated Content</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 850px;
            margin: auto;
            padding: 40px;
            line-height: 1.7;
            color: #222;
            background: #ffffff;
        }}
        h1, h2, h3 {{
            color: #111827;
        }}
        p {{
            font-size: 16px;
        }}
    </style>
</head>
<body>
{''.join(html_blocks)}
</body>
</html>
"""


def save_markdown(keyword, content):
    """Save generated content locally."""
    filename = f"{slugify(keyword)}-{datetime.now().strftime('%Y%m%d-%H%M%S')}.md"
    path = os.path.join(OUTPUT_DIR, filename)

    with open(path, "w", encoding="utf-8") as file:
        file.write(content)

    return path


# =========================
# SIDEBAR
# =========================

with st.sidebar:
    st.markdown("## ⚙️ Generator Settings")
    st.caption("Customize content before generating.")

    content_type = st.selectbox(
        "Content Type",
        [
            "Blog Post",
            "SEO Article",
            "LinkedIn Article",
            "Marketing Copy",
            "Product Article",
            "Educational Guide",
        ],
    )

    audience = st.selectbox(
        "Target Audience",
        [
            "Students",
            "Beginners",
            "Business Owners",
            "Tech Professionals",
            "Content Creators",
            "General Audience",
        ],
    )

    tone = st.selectbox(
        "Writing Tone",
        [
            "Professional",
            "Simple",
            "Friendly",
            "Educational",
            "Persuasive",
            "Human and Natural",
        ],
    )

    content_goal = st.selectbox(
        "Content Goal",
        [
            "Inform and educate",
            "Promote a product or service",
            "Explain a trending topic",
            "Generate social engagement",
            "Create SEO traffic",
        ],
    )

    word_count = st.selectbox(
        "Expected Length",
        [
            "Short: 400-600 words",
            "Medium: 700-1000 words",
            "Long: 1200+ words",
        ],
    )

    max_articles = st.slider(
        "RSS Sources to Use",
        min_value=3,
        max_value=12,
        value=6,
    )

    model_name = st.text_input(
        "OpenAI Model",
        value=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    )

    st.divider()

    api_key_status = get_api_key()

    if api_key_status and api_key_status not in ["your_api_key_here", "your_real_api_key_here"]:
        st.success("API key detected")
        st.caption("If quota is finished, safe demo mode will run automatically.")
    else:
        st.warning("No valid API key detected")
        st.caption("Demo mode will be used.")


# =========================
# HERO SECTION
# =========================

st.markdown(
    """
    <div class="hero-card">
        <div class="badge">🚀 Hackathon Project • RSS + AI + SEO</div>
        <div class="hero-title">
            AI-Powered <span class="gradient-text">Content Generator</span>
        </div>
        <div class="hero-subtitle">
            Generate research-based blog posts, SEO articles, LinkedIn content, and marketing copy.
            Enter a topic, fetch live RSS sources, generate polished content, and export it as Markdown or HTML.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

card1, card2, card3 = st.columns(3)

with card1:
    st.markdown(
        """
        <div class="feature-card">
            <div class="feature-icon">🔎</div>
            <div class="feature-title">Live Source Fetching</div>
            <div class="feature-text">Fetches relevant RSS/news sources from multiple platforms based on your keyword.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with card2:
    st.markdown(
        """
        <div class="feature-card">
            <div class="feature-icon">✨</div>
            <div class="feature-title">AI Writing Engine</div>
            <div class="feature-text">Generates structured, readable, SEO-friendly content using selected settings.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with card3:
    st.markdown(
        """
        <div class="feature-card">
            <div class="feature-icon">⬇️</div>
            <div class="feature-title">Export Ready</div>
            <div class="feature-text">Preview your final content and download it as Markdown or HTML for submission.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================
# MAIN APP
# =========================

st.markdown('<div class="section-title">Create Content</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="small-muted">Enter a topic, fetch sources, then generate your final content.</div>',
    unsafe_allow_html=True,
)

keyword = st.text_input(
    "Enter your topic or keyword",
    placeholder="Example: AI tools for students",
)

col1, col2 = st.columns(2)

with col1:
    fetch_button = st.button("🔎 Fetch RSS Sources", use_container_width=True)

with col2:
    generate_button = st.button("✨ Generate Content", use_container_width=True)


if "articles" not in st.session_state:
    st.session_state.articles = []

if "generated_content" not in st.session_state:
    st.session_state.generated_content = ""


if fetch_button:
    if not keyword.strip():
        st.warning("Please enter a topic first.")
    else:
        with st.spinner("Fetching RSS sources..."):
            st.session_state.articles = fetch_rss_articles(
                keyword=keyword,
                max_articles=max_articles,
            )

        if st.session_state.articles:
            st.success(f"Fetched {len(st.session_state.articles)} sources successfully.")
        else:
            st.warning("No sources found. Try another keyword or continue with generation.")


if st.session_state.articles:
    st.markdown('<div class="section-title">Fetched Sources</div>', unsafe_allow_html=True)

    for index, article in enumerate(st.session_state.articles, start=1):
        with st.expander(f"{index}. {article['title']}"):
            st.write(f"**Source:** {article['source']}")
            st.write(f"**Published:** {article['published']}")
            st.write(article["summary"] if article["summary"] else "No summary available.")
            st.write(f"**URL:** {article['link']}")


if generate_button:
    if not keyword.strip():
        st.warning("Please enter a topic first.")
    else:
        if not st.session_state.articles:
            with st.spinner("Fetching RSS sources first..."):
                st.session_state.articles = fetch_rss_articles(
                    keyword=keyword,
                    max_articles=max_articles,
                )

        with st.spinner("Generating professional content..."):
            generated_content = generate_ai_content(
                keyword=keyword,
                articles=st.session_state.articles,
                audience=audience,
                tone=tone,
                content_type=content_type,
                content_goal=content_goal,
                word_count=word_count,
                model_name=model_name,
            )

            st.session_state.generated_content = generated_content
            saved_path = save_markdown(keyword, generated_content)

        st.success(f"Content generated successfully. Saved locally: {saved_path}")


if st.session_state.generated_content:
    st.markdown('<div class="section-title">Generated Output</div>', unsafe_allow_html=True)

    preview_tab, raw_tab, export_tab = st.tabs(
        ["Markdown Preview", "Raw Markdown", "Export"]
    )

    with preview_tab:
        st.markdown(st.session_state.generated_content)

    with raw_tab:
        st.code(st.session_state.generated_content, language="markdown")

    with export_tab:
        html_content = markdown_to_html(st.session_state.generated_content)
        file_slug = slugify(keyword)

        st.download_button(
            label="⬇️ Download Markdown",
            data=st.session_state.generated_content,
            file_name=f"{file_slug}.md",
            mime="text/markdown",
            use_container_width=True,
        )

        st.download_button(
            label="⬇️ Download HTML",
            data=html_content,
            file_name=f"{file_slug}.html",
            mime="text/html",
            use_container_width=True,
        )

        st.info("For submission, use your GitHub repo link and Streamlit live demo link.")