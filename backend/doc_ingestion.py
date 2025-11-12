import yaml
import json
import markdown
from typing import Dict, List, Any, Tuple
from bs4 import BeautifulSoup


class DocumentParser:
    """Parse and extract information from API documentation"""

    @staticmethod
    def parse_openapi(content: str) -> Tuple[Dict[str, Any], List[Dict[str, str]]]:
        """
        Parse OpenAPI specification
        Returns: (parsed_spec, chunks_for_embedding)
        """
        try:
            # Try YAML first, then JSON
            try:
                spec = yaml.safe_load(content)
            except yaml.YAMLError:
                spec = json.loads(content)

            chunks = []

            # Extract general info
            if "info" in spec:
                info = spec["info"]
                chunks.append({
                    "section": "info",
                    "content": f"API: {info.get('title', 'N/A')}\nDescription: {info.get('description', 'N/A')}\nVersion: {info.get('version', 'N/A')}",
                    "metadata": {"type": "info"}
                })

            # Extract paths/endpoints
            if "paths" in spec:
                for path, methods in spec["paths"].items():
                    for method, details in methods.items():
                        if isinstance(details, dict):
                            summary = details.get("summary", "")
                            description = details.get("description", "")
                            parameters = details.get("parameters", [])

                            param_str = ""
                            if parameters:
                                param_str = "\nParameters:\n"
                                for param in parameters:
                                    param_str += f"  - {param.get('name', 'N/A')} ({param.get('in', 'N/A')}): {param.get('description', 'N/A')}\n"

                            chunks.append({
                                "section": f"{method.upper()} {path}",
                                "content": f"Endpoint: {method.upper()} {path}\nSummary: {summary}\nDescription: {description}{param_str}",
                                "metadata": {
                                    "type": "endpoint",
                                    "method": method.upper(),
                                    "path": path,
                                    "parameters": parameters
                                }
                            })

            return spec, chunks

        except Exception as e:
            raise ValueError(f"Failed to parse OpenAPI spec: {str(e)}")

    @staticmethod
    def parse_markdown(content: str) -> Tuple[str, List[Dict[str, str]]]:
        """
        Parse Markdown documentation
        Returns: (html_content, chunks_for_embedding)
        """
        # Convert markdown to HTML
        html = markdown.markdown(content, extensions=['extra', 'codehilite'])
        soup = BeautifulSoup(html, 'html.parser')

        chunks = []

        # Extract sections based on headings
        current_section = "Introduction"
        current_content = []

        for element in soup.descendants:
            if element.name in ['h1', 'h2', 'h3']:
                # Save previous section
                if current_content:
                    chunks.append({
                        "section": current_section,
                        "content": "\n".join(current_content),
                        "metadata": {"type": "markdown_section"}
                    })

                # Start new section
                current_section = element.get_text()
                current_content = []
            elif element.name in ['p', 'li', 'code', 'pre']:
                text = element.get_text().strip()
                if text:
                    current_content.append(text)

        # Save last section
        if current_content:
            chunks.append({
                "section": current_section,
                "content": "\n".join(current_content),
                "metadata": {"type": "markdown_section"}
            })

        return html, chunks


def ingest_document(title: str, doc_type: str, content: str) -> Tuple[Dict[str, Any], List[Dict[str, str]]]:
    """
    Ingest and parse a document
    Returns: (metadata, chunks)
    """
    parser = DocumentParser()

    if doc_type.lower() == "openapi":
        spec, chunks = parser.parse_openapi(content)
        metadata = {
            "title": spec.get("info", {}).get("title", title),
            "version": spec.get("info", {}).get("version", "N/A"),
            "parsed_spec": spec
        }
    elif doc_type.lower() == "markdown":
        html, chunks = parser.parse_markdown(content)
        metadata = {
            "title": title,
            "html": html
        }
    else:
        raise ValueError(f"Unsupported document type: {doc_type}")

    return metadata, chunks
