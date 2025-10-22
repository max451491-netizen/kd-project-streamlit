"""
Agent Utils Module
Utility functions for the AI agent system organized in toolkits.
"""
from typing import Optional, List
from datetime import datetime


class DateTimeKit:
    """Date and time utilities toolkit"""
    
    # Converts Greek date "Δημιουργήθηκε: 17/08/2025 19:38" to datetime
    @staticmethod
    def parse_greek_date(date_str: str) -> datetime:
        """Parse Greek date format 'Δημιουργήθηκε: 17/08/2025 19:38' to datetime object"""
        date_part = date_str.replace("Δημιουργήθηκε: ", "")
        return datetime.strptime(date_part, "%d/%m/%Y %H:%M")

    # Converts date string "2025-08-17" or "17/08/2025" to datetime
    @staticmethod
    def parse_date_string(date_str: str) -> datetime:
        """Parse date string in YYYY-MM-DD or DD/MM/YYYY format"""
        if '-' in date_str:
            return datetime.strptime(date_str, "%Y-%m-%d").date()
        else:
            return datetime.strptime(date_str, "%d/%m/%Y").date()

    # Translates Greek/English time words to "after" or "before"
    @staticmethod
    def normalize_time_filter(time_filter: str) -> tuple[str, bool]:
        """
        Convert Greek/English time filter words to standard 'after' or 'before'
        
        Args:
            time_filter: Time filter in Greek or English (with or without accents)
            
        Returns:
            Tuple of (normalized_filter, is_confident)
            - normalized_filter: 'after' or 'before' as standardized strings
            - is_confident: True if we recognized the word, False if we're guessing
            
        Example:
            normalize_time_filter("μετά") -> ("after", True)
            normalize_time_filter("μετα") -> ("after", True) 
            normalize_time_filter("xyz") -> ("after", False)  # unclear, defaulting
        """
        # Step 1: Clean the input
        filter_word = time_filter.lower().strip()
        
        # Step 2: Remove Greek accents
        accent_map = {
            'ά': 'α', 'έ': 'ε', 'ή': 'η', 'ί': 'ι', 'ό': 'ο', 'ύ': 'υ', 'ώ': 'ω',
            'ΐ': 'ι', 'ΰ': 'υ'  # diaeresis with accent
        }
        for accented, plain in accent_map.items():
            filter_word = filter_word.replace(accented, plain)
        
        # Step 3: Check against word lists (now all without accents)
        # Greek and English synonyms for "after"
        if filter_word in ["after", "μετα", "meta", "later", "past", "απο", "αργοτερα"]:
            return "after", True
        
        # Greek and English synonyms for "before"  
        elif filter_word in ["before", "πριν", "prin", "earlier", "prior", "προ", "νωριτερα"]:
            return "before", True
        
        # Default fallback - we're not confident about this
        else:
            return "after", False


class ArticleProcessingKit:
    """Article processing utilities toolkit"""
    
    # Returns only articles from a specific date
    @staticmethod
    def filter_by_date(articles: List[dict], target_date: datetime.date) -> List[dict]:
        """Filter articles matching a specific date"""
        matching_articles = []
        for article in articles:
            try:
                article_datetime = DateTimeKit.parse_greek_date(article['date'])
                if article_datetime.date() == target_date:
                    matching_articles.append(article)
            except Exception as e:
                print(MessageKit.parsing_date_error(article.get('article_id'), e))
                continue
        return matching_articles

    # Returns articles from specific date before/after specific time
    @staticmethod
    def filter_by_date_and_time(articles: List[dict], target_date: datetime.date, target_datetime: datetime, normalized_filter: str) -> List[dict]:
        """Filter articles by date and time (before/after specific time)"""
        matching_articles = []
        for article in articles:
            try:
                article_datetime = DateTimeKit.parse_greek_date(article['date'])
                # Check if same date AND matches time filter
                if article_datetime.date() == target_date:
                    if normalized_filter == "after" and article_datetime > target_datetime:
                        matching_articles.append(article)
                    elif normalized_filter == "before" and article_datetime < target_datetime:
                        matching_articles.append(article)
            except Exception as e:
                print(MessageKit.parsing_date_error(article.get('article_id'), e))
                continue
        return matching_articles

    # Removes "Διαβάστε περισσότερα:" from article summary
    @staticmethod
    def extract_summary(article: dict) -> str:
        """Extract clean summary without 'Read more' part"""
        summary_text = article.get('summary', '')
        if 'Διαβάστε περισσότερα:' in summary_text:
            summary_text = summary_text.split('Διαβάστε περισσότερα:')[0].strip()
        return summary_text

    # Finds article by ID, title, or URL
    @staticmethod
    def find_article(articles: List[dict], identifier: str) -> Optional[dict]:
        """Find article by ID, title, or URL"""
        try:
            article_id = int(identifier)
            for article in articles:
                if article.get('article_id') == article_id:
                    return article
        except ValueError:
            identifier_lower = identifier.lower()
            for article in articles:
                if identifier_lower in article.get('title', '').lower():
                    return article
                elif identifier in article.get('url', ''):
                    return article
        return None


class ArticleFormattingKit:
    """Article formatting utilities toolkit"""
    
    # Formats article as: **Title**\nSummary\nRead more: URL
    @staticmethod
    def simple(article: dict) -> str:
        """Format article for simple text output"""
        summary = ArticleProcessingKit.extract_summary(article)
        title = article.get('title', 'No Title')
        url = article.get('url', 'No URL')
        
        return f"**{title}**\n\n{summary}\n\n{url}"

    # Formats article with title, summary, and read more link
    @staticmethod
    def detailed(article: dict) -> str:
        """Format article for detailed text output"""
        summary = ArticleProcessingKit.extract_summary(article)
        return f"{article.get('title')}\n\n{summary}\n\nΔιαβάστε ολόκληρο το άρθρο: {article.get('url')}"

    # Formats one article detail (title, date, content, etc.) in Greek
    @staticmethod
    def single_detail(article: dict, detail_type: str, summary_text: str) -> str:
        """Format a single article detail"""
        if detail_type == "title":
            return f"Τίτλος: {article.get('title', 'Χωρίς τίτλο')}"
        elif detail_type == "description":
            return f"Περιγραφή: {article.get('description', 'Χωρίς περιγραφή')}"
        elif detail_type == "content":
            return f"Πλήρες Περιεχόμενο:\n{article.get('content', 'Χωρίς περιεχόμενο')}"
        elif detail_type == "summary":
            return f"Περίληψη: {summary_text}"
        elif detail_type == "date":
            return f"Ημερομηνία: {article.get('date', 'Χωρίς ημερομηνία')}"
        elif detail_type == "url":
            return f"Σύνδεσμος: {article.get('url', 'Χωρίς URL')}"
        elif detail_type == "id":
            return f"ID Άρθρου: {article.get('article_id', 'Χωρίς ID')}"
        return ""

    # Formats multiple article details separated by double newlines
    @staticmethod
    def multiple_details(article: dict, detail_types: List[str], summary_text: str) -> str:
        """Format multiple article details"""
        result_parts = []
        for detail in detail_types:
            formatted_detail = ArticleFormattingKit.single_detail(article, detail.strip(), summary_text)
            if formatted_detail:
                result_parts.append(formatted_detail)
        return "\n\n".join(result_parts)

    # Formats complete article with all details in Greek template
    @staticmethod
    def all_details(article: dict) -> str:
        """Format all article details"""
        summary_text = ArticleProcessingKit.extract_summary(article)
        return f"""Πλήρη Στοιχεία Άρθρου:

Τίτλος: {article.get('title', 'Χωρίς τίτλο')}

Ημερομηνία: {article.get('date', 'Χωρίς ημερομηνία')}

Περιγραφή: {article.get('description', 'Χωρίς περιγραφή')}

Περίληψη: {summary_text}

Πλήρες Κείμενο:
{article.get('content', 'Χωρίς περιεχόμενο')}

Σύνδεσμος: {article.get('url', 'Χωρίς URL')}
ID Άρθρου: {article.get('article_id', 'Χωρίς ID')}"""



class MessageKit:
    """User messages toolkit (errors, UI, notifications)"""
    
    # Returns error message for date parsing failures
    @staticmethod
    def parsing_date_error(article_id, error):
        """Error message for date parsing failures"""
        return f"Error parsing date for article {article_id}: {error}"
    
    
    
    
