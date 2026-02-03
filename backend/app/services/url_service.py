"""
URL service for secure fetching and sanitization of web pages.
"""
import httpx
import re
from typing import Optional, Dict, Any
from bs4 import BeautifulSoup
import ipaddress
import urllib.parse

class URLService:
    """Service for securely fetching and analyzing web pages."""
    
    @staticmethod
    def is_safe_url(url: str) -> bool:
        """
        Check if a URL is safe to fetch (SSRF protection).
        Blocks private IP ranges and internal hostnames.
        """
        try:
            parsed = urllib.parse.urlparse(url)
            if parsed.scheme not in ["http", "https"]:
                return False
            
            hostname = parsed.hostname
            if not hostname:
                return False
            
            # Basic SSRF protection - block common private ranges
            # In a real production environment, you should resolve DNS and check the IP.
            # Here we do a basic check on the hostname and common patterns.
            private_patterns = [
                r"^localhost$",
                r"^127\.",
                r"^10\.",
                r"^172\.(1[6-9]|2[0-9]|3[0-1])\.",
                r"^192\.168\.",
                r"^0\.0\.0\.0$",
            ]
            
            for pattern in private_patterns:
                if re.match(pattern, hostname):
                    return False
            
            # Try parsing as IP to be sure
            try:
                ip = ipaddress.ip_address(hostname)
                if ip.is_private or ip.is_loopback:
                    return False
            except ValueError:
                pass
                
            return True
        except Exception:
            return False

    @staticmethod
    async def fetch_page_content(url: str, timeout: int = 15) -> Dict[str, Any]:
        """
        Fetch web page content securely.
        
        Returns:
            Dictionary with title, text, and structure info.
        """
        if not URLService.is_safe_url(url):
            raise ValueError("URL is not allowed for security reasons.")
            
        async with httpx.AsyncClient(follow_redirects=True, timeout=timeout) as client:
            headers = {
                "User-Agent": "AI-Testing-Agent/1.0 (QA Research Assistant)",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
            }
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            
            # Limit size to 2MB to prevent memory issues
            if len(response.text) > 2 * 1024 * 1024:
                raise ValueError("Page content too large.")
                
            return URLService.sanitize_html(response.text, url)

    @staticmethod
    def sanitize_html(html: str, url: str) -> Dict[str, Any]:
        """
        Extract meaningful testing context from HTML.
        Focuses on UI elements and structure.
        """
        soup = BeautifulSoup(html, "html.parser")
        
        # Remove script and style elements
        for script in soup(["script", "style", "meta", "noscript", "header", "footer"]):
            script.decompose()
            
        # Extract title
        title = soup.title.string.strip() if soup.title else "Unknown Page"
        
        # Extract UI Elements
        elements = []
        
        # Forms and Inputs
        for form in soup.find_all("form"):
            form_info = {"type": "form", "action": form.get("action"), "inputs": []}
            for input_tag in form.find_all(["input", "select", "textarea", "button"]):
                form_info["inputs"].append({
                    "tag": input_tag.name,
                    "type": input_tag.get("type", "text"),
                    "name": input_tag.get("name"),
                    "id": input_tag.get("id"),
                    "placeholder": input_tag.get("placeholder"),
                    "label": input_tag.text.strip() if input_tag.text else None
                })
            elements.append(form_info)
            
        # Buttons outside forms
        for btn in soup.find_all("button"):
            if not btn.find_parent("form"):
                elements.append({
                    "type": "button",
                    "text": btn.text.strip(),
                    "id": btn.get("id")
                })
                
        # Links
        links = []
        for a in soup.find_all("a", href=True):
            if len(links) < 20: # Limit links to avoid noise
                links.append({"text": a.text.strip(), "href": a.get("href")})

        # Get text content
        text = soup.get_text(separator="\n")
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        clean_text = "\n".join(chunk for chunk in chunks if chunk)

        return {
            "url": url,
            "title": title,
            "text": clean_text[:5000], # Limit text for prompt context
            "elements": elements[:30]   # Limit elements
        }
