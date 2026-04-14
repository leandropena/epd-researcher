import os
import requests
from crewai_tools import tool

@tool("create_mironode")
def create_mironode(content: str, x: int = 0, y: int = 0) -> str:
    """
    Creates a new App Card on the Miro board with specified content. 
    Use this to record strategic decisions or technical insights.
    """
    # Replace with your actual Board ID and OAuth Access Token
    board_id = "YOUR_BOARD_ID"
    access_token = os.getenv("MIRO_ACCESS_TOKEN")
    
    url = f"https://api.miro.com/v2/boards/{board_id}/app_cards"
    
    payload = {
        "data": {
            "title": "AI Strategic Insight",
            "description": content
        },
        "position": {"x": x, "y": y}
    }
    
    headers = {
        "accept": "application/json",
        "content-type": "application/json",
        "authorization": "Bearer {access_token}"
    }

    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 201:
        return f"Successfully created node: {response.json().get('id')}"
    else:
        return f"Failed to create node: {response.text}"