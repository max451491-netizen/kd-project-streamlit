"""
Agent Tools Module
Defines tools the AI agent can use to interact with the article system.
"""

from datetime import datetime
from typing import List
from pydantic_ai import ModelRetry
from agent.dependencies import ArticleDatabase
from agent.utils import DateTimeKit, ArticleProcessingKit, ArticleFormattingKit

# Main article query functions
def get_articles_by_date_and_time(date_str: str, time_str: str = None, time_filter: str = "after") -> List[str]:
    """
    Get articles from a specific date, optionally filtered by time
    
    Args:
        date_str: Date in format 'YYYY-MM-DD' or 'DD/MM/YYYY' or 'today'
        time_str: Optional time in format 'HH:MM'. If not provided, returns all articles from the date
        time_filter: 'after' or 'before' to filter articles after or before the specified time (default: 'after', only used if time_str is provided)
    
    Returns:
        List of formatted text strings ready for copy-paste
    
    Example:
        get_articles_by_date_and_time("2025-08-17")  # All articles from Aug 17
        get_articles_by_date_and_time("today")  # All articles from today
        get_articles_by_date_and_time("today", "12:00")  # Today's articles after noon
        get_articles_by_date_and_time("2025-08-17", "14:30", "after")  # Aug 17 after 2:30 PM
        get_articles_by_date_and_time("17/08/2025", "09:00", "before")  # Same date, before 9 AM
    """
    # Load articles from PostgreSQL
    articles_db = ArticleDatabase.load()
    articles = [article.__dict__ for article in articles_db.articles]  # Convert to dict format
    
    # Parse the date
    # Handle "today" keyword
    if date_str.lower() == "today":
        target_date = datetime.now().date()
    else:
        # Parse target date
        target_date = DateTimeKit.parse_date_string(date_str)
    
    # Apply filters
    if time_str is None:
        # Filter articles by date only
        matching_articles = ArticleProcessingKit.filter_by_date(articles, target_date)
    else:
        # Parse time
        time_parts = time_str.split(":")
        hour = int(time_parts[0])
        minute = int(time_parts[1])
        
        # Create target datetime
        target_datetime = datetime.combine(target_date, datetime.min.time().replace(hour=hour, minute=minute))
        
        # Normalize and validate time filter
        normalized_filter, is_confident = DateTimeKit.normalize_time_filter(time_filter)
        
        # Filter articles by date and time
        matching_articles = ArticleProcessingKit.filter_by_date_and_time(articles, target_date, target_datetime, normalized_filter)
    
    # Sort articles
    matching_articles.sort(key=lambda x: DateTimeKit.parse_greek_date(x['date']), reverse=True)
    
    # Format articles for output
    simplified_articles = []
    for article in matching_articles:
        # Use simple format for date-only queries, detailed format for time-filtered queries
        if time_str is None:
            simplified_articles.append(ArticleFormattingKit.simple(article))
        else:
            simplified_articles.append(ArticleFormattingKit.detailed(article))
    
    return simplified_articles

def get_article_details(identifier: str, detail_type: str = "all") -> str:
    """
    Get detailed information about a specific article
    
    Args:
        identifier: Article ID, title (or part of it), or URL to identify the article
        detail_type: What to return - "all", "title", "description", "content", "summary", "date", "url"
                    or combinations like "title,summary" or "date,url,content"
    
    Returns:
        Formatted string with requested article details
    
    Example:
        get_article_details("2184", "all")  # Get all details for article 2184
        get_article_details("Εύζωνες", "content")  # Get full content only
        get_article_details("2186", "title,summary")  # Get title and summary
        get_article_details("2186", "date,url,content")  # Get date, URL and content
    """
    # Load articles from PostgreSQL
    articles_db = ArticleDatabase.load()
    articles = [article.__dict__ for article in articles_db.articles]  # Convert to dict format
    
    # Parse identifier
    # Check if identifier is numeric (article ID)
    try:
        article_id = int(identifier)
        search_type = "article_id"
    except ValueError:
        # Not numeric, could be title or URL
        if identifier.startswith('http') or 'kinimadimokratias.gr' in identifier:
            search_type = "url"
        else:
            search_type = "title"
    
    # Find the article
    found_article = ArticleProcessingKit.find_article(articles, identifier)
    
    if not found_article:
        raise ModelRetry(f"Δεν βρέθηκε άρθρο με identifier: {identifier}")
    
    # Process detail type request
    # Extract clean summary
    summary_text = ArticleProcessingKit.extract_summary(found_article)
    
    # Format response based on detail type
    if ',' in detail_type:
        detail_types = [dt.strip() for dt in detail_type.split(',')]
        formatted_response = ArticleFormattingKit.multiple_details(found_article, detail_types, summary_text)
    elif detail_type == "all" or detail_type not in ["title", "description", "content", "summary", "date", "url", "id"]:
        formatted_response = ArticleFormattingKit.all_details(found_article)
    else:
        formatted_response = ArticleFormattingKit.single_detail(found_article, detail_type, summary_text)
    
    return formatted_response