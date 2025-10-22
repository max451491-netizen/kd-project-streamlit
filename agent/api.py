"""
FastAPI wrapper for KD Agent with AG-UI Protocol Support
"""

import sys
import os
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.kd_agent import kd_agent

# Create FastAPI app
app = FastAPI(title="KD Articles API")

# Request models
class QueryRequest(BaseModel):
    query: str

# Simple endpoint
@app.get("/")
async def root():
    return {"message": "KD Articles API is running"}

# Health check endpoint
@app.get("/health")
async def health_check():
    """Check if the API and its dependencies are working"""
    try:
        # Check 1: Can we import the agent?
        from agent.kd_agent import kd_agent
        
        # Check 2: Can we connect to PostgreSQL?
        from agent.dependencies import get_db_connection
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Check 3: Can we read from the database?
            cursor.execute("SELECT COUNT(*) FROM articles")
            articles_count = cursor.fetchone()[0]
            
            cursor.close()
            conn.close()
            
        except Exception as db_error:
            return {"status": "unhealthy", "error": f"Database error: {str(db_error)}"}
        
        return {
            "status": "healthy",
            "checks": {
                "agent": "ok",
                "database": "ok",
                "articles_count": articles_count
            }
        }
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

# Main agent endpoint
@app.post("/query")
async def query_agent(request: QueryRequest):
    """Send a query to the AI agent"""
    try:
        result = await kd_agent.run(request.query)
        # Extract the actual text from the response
        if hasattr(result, 'data'):
            response_text = result.data
        elif hasattr(result, 'output'):
            response_text = result.output
        else:
            response_text = str(result)
        return {"result": response_text}
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {str(e)}")  # Add this line
        import traceback
        traceback.print_exc()  # Add this line too
        raise HTTPException(status_code=500, detail=str(e))

# AG-UI Protocol endpoint using handle_ag_ui_request (recommended approach)
from pydantic_ai.ag_ui import handle_ag_ui_request

@app.post("/ag-ui")
async def ag_ui_endpoint(request: Request):
    """
    AG-UI Protocol endpoint that handles the real Agent User Interaction Protocol
    This follows the official Pydantic AI documentation approach
    """
    return await handle_ag_ui_request(kd_agent, request)
    
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)