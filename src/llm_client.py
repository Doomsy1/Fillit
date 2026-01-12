"""
LLM client for generating text completions using Groq API.
"""

import asyncio
from groq import Groq
from src.config import config


class LLMClient:
    """Handles LLM API calls for text completion."""
    
    def __init__(self):
        self.client = Groq(api_key=config.GROQ_API_KEY)
        self.model = config.LLM_MODEL
        self.max_tokens = config.LLM_MAX_TOKENS
        self.temperature = config.LLM_TEMPERATURE
    
    def get_completion(self, text: str) -> str:
        """
        Get a text completion for the given input.
        
        Args:
            text: The text to complete
            
        Returns:
            The completion text (not including the original text)
        """
        if not text.strip():
            return ''
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        'role': 'system',
                        'content': (
                            'You are an autocomplete assistant. '
                            'Complete the user\'s text naturally and concisely. '
                            'Only output the completion, NOT the original text. '
                            'Keep completions short (1-2 sentences max). '
                            'Do not add quotes or formatting.'
                        )
                    },
                    {
                        'role': 'user',
                        'content': f'Complete this text: {text}'
                    }
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature,
            )
            
            completion = response.choices[0].message.content
            return completion.strip() if completion else ''
            
        except Exception as e:
            print(f'LLM error: {e}')
            return ''
    
    async def get_completion_async(self, text: str) -> str:
        """Async wrapper for get_completion."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.get_completion, text)


# Singleton instance
llm_client = LLMClient()
