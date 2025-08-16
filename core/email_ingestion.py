# core/email_ingestion.py
import json
from pathlib import Path
from typing import Dict, Any, List
from utils.logger import get_logger

logger = get_logger(__name__)

def fetch_email(simulate: bool = True) -> Dict[str, Any]:
    """
    Fetches emails. If simulate=True, load emails from a JSON file.
    
    Args:
        simulate: Whether to simulate email fetching from JSON file
        
    Returns:
        Dict containing:
            - success: Boolean indicating if operation was successful
            - emails: List of emails fetched
            - error_message: Error message if operation failed
    """
    if simulate:
        # Construct the path to the JSON file dynamically
        email_file = Path(__file__).parent.parent / "sample_emails.json"
        
        try:
            with open(email_file, "r") as f:
                emails = json.load(f)
            return {
                "success": True,
                "emails": emails,
                "error_message": None
            }
        except FileNotFoundError:
            error_msg = f"Error: {email_file} not found. Ensure the JSON file is correctly placed."
            logger.error(error_msg)
            return {
                "success": False,
                "emails": [],
                "error_message": error_msg
            }
    else:
        # Implement IMAP/POP3 integration if needed
        return {
            "success": True,
            "emails": [],
            "error_message": "IMAP/POP3 integration not implemented"
        }



# addede implementation that reads the email from a JSON file
# added als the part wherre it reads the port number to make sure if runing locally