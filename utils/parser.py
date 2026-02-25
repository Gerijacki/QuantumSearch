from bs4 import BeautifulSoup
import re

class Parser:
    @staticmethod
    def clean_html(html_content: str):
        soup = BeautifulSoup(html_content, 'html.parser')

        # Remove script and style elements
        for script_or_style in soup(["script", "style"]):
            script_or_style.decompose()

        # Get text
        text = soup.get_text()

        # Break into lines and remove leading and trailing whitespace
        lines = (line.strip() for line in text.splitlines())
        # Break multi-headlines into a line each
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        # Drop blank lines
        text = ' '.join(chunk for chunk in chunks if chunk)

        # Basic normalization
        text = text.lower()
        text = re.sub(r'[^a-zA-Z0-9\s]', '', text)

        return {
            "title": soup.title.string if soup.title else "No Title",
            "content": text
        }
