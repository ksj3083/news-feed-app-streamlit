import streamlit as st
import feedparser
from datetime import datetime
import requests

st.set_page_config(
    page_title="Software Testing News",
    page_icon="🧪",
    layout="wide"
)

st.title("🧪 Software Testing News")
st.markdown("Latest news and updates from the software testing world")

@st.cache_data(ttl=600)  # Cache for 10 minutes
def fetch_news(query="software testing", num_articles=20):
    """Fetch news from Google News RSS feed"""
    try:
        # URL encode the query
        import urllib.parse
        encoded_query = urllib.parse.quote(query)
        
        # Google News RSS URL
        rss_url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
        
        # Parse the RSS feed
        feed = feedparser.parse(rss_url)
        
        # Debug information
        debug_info = {
            'feed_url': rss_url,
            'feed_status': getattr(feed, 'status', 'No status'),
            'entries_count': len(feed.entries),
            'bozo': feed.bozo,
            'bozo_exception': str(feed.bozo_exception) if feed.bozo else None
        }
        
        articles = []
        for entry in feed.entries[:num_articles]:
            # Handle source more carefully
            source = 'Unknown'
            if hasattr(entry, 'source') and hasattr(entry.source, 'title'):
                source = entry.source.title
            elif hasattr(entry, 'source') and isinstance(entry.source, dict):
                source = entry.source.get('title', 'Unknown')
            
            article = {
                'title': entry.get('title', 'No title'),
                'link': entry.get('link', '#'),
                'published': entry.get('published', 'N/A'),
                'source': source,
                'description': entry.get('summary', '')
            }
            articles.append(article)
        
        return articles, None, debug_info
    except Exception as e:
        import traceback
        return [], str(e) + "\n" + traceback.format_exc(), None

# Sidebar options
st.sidebar.header("Settings")
search_query = st.sidebar.text_input(
    "Search Query",
    value="software testing",
    help="Enter keywords to search for news"
)

num_articles = st.sidebar.slider(
    "Number of Articles",
    min_value=5,
    max_value=50,
    value=20,
    step=5
)

refresh_button = st.sidebar.button("🔄 Refresh News")

# Fetch news
with st.spinner("Fetching latest news..."):
    articles, error, debug_info = fetch_news(search_query, num_articles)

# Show debug info in expander
if debug_info:
    with st.expander("🔍 Debug Information"):
        st.json(debug_info)

if error:
    st.error(f"Error fetching news: {error}")
    st.info("Please check your internet connection and try again.")
else:
    if articles:
        st.success(f"Found {len(articles)} articles")
        
        # Display articles
        for idx, article in enumerate(articles, 1):
            with st.container():
                col1, col2 = st.columns([4, 1])
                
                with col1:
                    st.markdown(f"### {idx}. [{article['title']}]({article['link']})")
                    if article['description']:
                        # Remove HTML tags from description
                        import re
                        clean_desc = re.sub('<.*?>', '', article['description'])
                        st.markdown(clean_desc)
                
                with col2:
                    st.caption(f"📰 {article['source']}")
                    st.caption(f"🕐 {article['published']}")
                
                st.divider()
    else:
        st.warning("No articles found. Try adjusting your search query.")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("### About")
st.sidebar.info(
    "This app fetches the latest software testing news from Google News RSS feed. "
    "News is cached for 10 minutes to improve performance."
)
