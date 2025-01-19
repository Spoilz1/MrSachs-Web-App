
import os

class Configurations:
    def __init__(self):
        self.API_KEY = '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'
        if not self.API_KEY:
            raise ValueError("API key not found. Please set the OPENAI_API_KEY environment variable.")
        self.headers = {
            "chat": {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.API_KEY}"
            }
        }
        self.base_url = "https://api.openai.com/v1"  
        self.endpoints = {
            "URL": "https://api.openai.com",
            "chat": self.base_url + "/chat/completions",  
        }

    def get_api_key(self):
        return self.API_KEY

    def get_header(self, service):
        return self.headers.get(service, None)

    def get_endpoint(self, service):
        return self.endpoints.get(service, None)

    def update_api_key(self, new_key):
        self.API_KEY = new_key
        # Update the Authorization header with the new key
        self.headers["chat"]["Authorization"] = f"Bearer {self.API_KEY}"

    def update_endpoint(self, service, new_url):
        if service in self.endpoints:
            self.endpoints[service] = new_url

    def update_header(self, service, key, value):
        if service in self.headers:
            self.headers[service][key] = value