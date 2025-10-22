"""
Agent Dependencies Module
True external dependencies that cannot be fixed with coding.
"""
from dataclasses import dataclass
from typing import List, Optional
import os
import psycopg2
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_db_connection():
    """Get PostgreSQL database connection"""
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        raise Exception("DATABASE_URL not found in .env file")
    return psycopg2.connect(database_url)

@dataclass
class ArticleSchema:
    """Schema/structure of a single article in PostgreSQL articles table"""
    article_id: int
    title: str
    description: str
    date: str
    content: str
    url: str
    summary: Optional[str] = None

@dataclass
class ArticleDatabase:
    """The complete database of articles that the agent queries"""
    articles: List[ArticleSchema]
    
    @classmethod
    def load(cls) -> 'ArticleDatabase':
        """Load all articles from the PostgreSQL articles table"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            # Query all articles from the articles table
            cursor.execute("""
                SELECT article_id, title, description, 
                       TO_CHAR(date, 'Δημιουργήθηκε: DD/MM/YYYY HH24:MI') as date,
                       content, url, summary 
                FROM articles 
                ORDER BY date DESC
            """)
            
            # Convert rows to ArticleSchema objects
            articles = []
            for row in cursor.fetchall():
                article = ArticleSchema(
                    article_id=row[0],
                    title=row[1],
                    description=row[2],
                    date=row[3],
                    content=row[4],
                    url=row[5],
                    summary=row[6]
                )
                articles.append(article)
            
            return cls(articles=articles)

        finally:
            cursor.close()
            conn.close()