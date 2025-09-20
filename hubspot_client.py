import os
from hubspot import HubSpot
from dotenv import load_dotenv

load_dotenv()

class HubSpotClient:
    def __init__(self):
        self.client = HubSpot(access_token=os.getenv('HUBSPOT_ACCESS_TOKEN'))
    
    def create_contact(self, email: str, firstname: str, lastname: str) -> dict:
        """Create a new contact in HubSpot"""
        try:
            # Using the correct API structure for HubSpot API client v12+
            contact_data = {
                "properties": {
                    "email": email,
                    "firstname": firstname,
                    "lastname": lastname
                }
            }
            
            response = self.client.crm.contacts.basic_api.create(
                simple_public_object_input_for_create=contact_data
            )
            return {"success": True, "contact_id": str(response.id)}
        
        except Exception as e:
            print(f"HubSpot API Error: {e}")  # Add logging for debugging
            return {"success": False, "error": str(e)}
    
    def get_contact_by_email(self, email: str) -> list:
        """Check if contact already exists"""
        try:
            search_request = {
                "filterGroups": [{
                    "filters": [{
                        "propertyName": "email",
                        "operator": "EQ",
                        "value": email
                    }]
                }]
            }
            
            response = self.client.crm.contacts.search_api.do_search(
                public_object_search_request=search_request
            )
            return response.results
        except Exception as e:
            print(f"Error searching contact: {e}")
            return []
    
    def get_all_contacts(self, limit: int = 100) -> list:
        """Get all contacts from HubSpot"""
        try:
            response = self.client.crm.contacts.basic_api.get_page(
                limit=limit,
                properties=["firstname", "lastname", "email", "createdate", "lastmodifieddate"]
            )
            return response.results
        except Exception as e:
            print(f"Error fetching all contacts: {e}")
            return []
