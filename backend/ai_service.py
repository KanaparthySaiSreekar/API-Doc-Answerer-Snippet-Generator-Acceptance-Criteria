from typing import List, Dict, Any, Tuple
from openai import OpenAI
from config import settings
import json
import re


class AIService:
    """AI service for question answering and code generation"""

    def __init__(self):
        if not settings.openai_api_key:
            raise ValueError("OpenAI API key not configured. Set OPENAI_API_KEY environment variable.")
        self.client = OpenAI(api_key=settings.openai_api_key)

    def generate_answer_with_citations(
        self,
        question: str,
        context_chunks: List[Dict[str, Any]]
    ) -> Tuple[str, List[Dict[str, str]]]:
        """
        Generate an answer with citations from the provided context
        Returns: (answer, citations)
        """
        # Build context from chunks
        context_text = "\n\n".join([
            f"[Source: {chunk['metadata'].get('section', 'Unknown')}]\n{chunk['content']}"
            for chunk in context_chunks
        ])

        prompt = f"""You are an API documentation expert. Answer the user's question based ONLY on the provided documentation context.

Requirements:
1. Provide a clear, concise answer (3-6 sentences)
2. Reference specific sections from the documentation
3. Do NOT make up information not present in the context
4. If the context doesn't contain enough information, say so clearly

Documentation Context:
{context_text}

User Question: {question}

Please provide:
1. Your answer
2. Citations in the format: [Source Name] - "quoted text from source"

Answer:"""

        response = self.client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": "You are a helpful API documentation assistant that provides accurate, grounded answers with proper citations."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=800
        )

        answer = response.choices[0].message.content

        # Extract citations from answer and context
        citations = self._extract_citations(answer, context_chunks)

        return answer, citations

    def _extract_citations(
        self,
        answer: str,
        context_chunks: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        """Extract citations from the answer"""
        citations = []

        # Try to extract explicit citations from answer
        citation_pattern = r'\[([^\]]+)\]\s*-\s*"([^"]+)"'
        matches = re.findall(citation_pattern, answer)

        if matches:
            for source, content in matches:
                citations.append({
                    "source": source,
                    "content": content
                })

        # If no explicit citations found, use the top context chunks
        if not citations:
            for chunk in context_chunks[:3]:
                citations.append({
                    "source": chunk['metadata'].get('section', 'Documentation'),
                    "content": chunk['content'][:200] + "..." if len(chunk['content']) > 200 else chunk['content'],
                    "doc_id": chunk['metadata'].get('doc_id')
                })

        return citations[:5]  # Limit to 5 citations

    def generate_code_snippets(
        self,
        question: str,
        answer: str,
        context_chunks: List[Dict[str, Any]],
        languages: List[str] = ["curl", "python"]
    ) -> List[Dict[str, str]]:
        """
        Generate code snippets in multiple languages
        Returns: List of {language, code} dicts
        """
        snippets = []

        # Extract API details from context
        api_details = self._extract_api_details(context_chunks)

        for language in languages:
            snippet = self._generate_snippet_for_language(
                question, answer, api_details, language
            )
            if snippet:
                snippets.append({
                    "language": language,
                    "code": snippet
                })

        return snippets

    def _extract_api_details(self, context_chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract API endpoint details from context"""
        details = {
            "endpoints": [],
            "base_url": "https://api.example.com",
            "auth": None
        }

        for chunk in context_chunks:
            metadata = chunk.get('metadata', {})
            if metadata.get('type') == 'endpoint':
                details["endpoints"].append({
                    "method": metadata.get('method', 'GET'),
                    "path": metadata.get('path', '/'),
                    "parameters": metadata.get('parameters', [])
                })

        return details

    def _generate_snippet_for_language(
        self,
        question: str,
        answer: str,
        api_details: Dict[str, Any],
        language: str
    ) -> str:
        """Generate a code snippet for a specific language"""
        endpoints_str = json.dumps(api_details.get("endpoints", []), indent=2)

        prompt = f"""Generate a {language} code snippet that demonstrates the answer to this question: "{question}"

Answer context: {answer}

Available API endpoints:
{endpoints_str}

Requirements:
1. Use actual paths and parameters from the API details above
2. Include proper error handling
3. Add brief comments
4. Make it syntactically correct and runnable
5. Use realistic example values

Generate ONLY the code snippet, no additional explanation:"""

        response = self.client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": f"You are an expert {language} programmer. Generate clean, correct code snippets."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=500
        )

        code = response.choices[0].message.content.strip()

        # Clean up markdown code blocks if present
        code = re.sub(r'^```\w*\n', '', code)
        code = re.sub(r'\n```$', '', code)

        return code


# Global instance (will be initialized when needed)
_ai_service = None


def get_ai_service() -> AIService:
    """Get or create AI service instance"""
    global _ai_service
    if _ai_service is None:
        _ai_service = AIService()
    return _ai_service
