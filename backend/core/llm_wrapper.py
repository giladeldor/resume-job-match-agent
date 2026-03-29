import os
from typing import Optional, Dict, Any, List
from litellm import completion, acompletion
import json
from dotenv import load_dotenv

load_dotenv()


class ModelConfig:
    """Configuration for different model tasks"""
    
    EXTRACTION = {
        "model": os.getenv("EXTRACTION_MODEL", "gpt-4o-mini"),
        "temperature": 0.1,
        "max_tokens": 2000,
    }
    
    SCORING = {
        "model": os.getenv("SCORING_MODEL", "gpt-4o-mini"),
        "temperature": 0.3,
        "max_tokens": 1000,
    }
    
    REWRITING = {
        "model": os.getenv("REWRITING_MODEL", "gpt-4"),
        "temperature": 0.7,
        "max_tokens": 2000,
    }
    
    COACHING = {
        "model": os.getenv("COACHING_MODEL", "gpt-4"),
        "temperature": 0.6,
        "max_tokens": 1500,
    }


class LLMWrapper:
    """Wrapper for LiteLLM with model routing and error handling"""
    
    @staticmethod
    async def call(
        messages: List[Dict[str, str]],
        task_type: str = "extraction",
        response_format: Optional[Dict[str, Any]] = None,
        max_retries: int = 3,
        **kwargs
    ) -> str:
        """
        Make an async LLM call with automatic model routing
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            task_type: One of 'extraction', 'scoring', 'rewriting', 'coaching'
            response_format: Optional JSON schema for structured output
            max_retries: Number of retry attempts on failure
            **kwargs: Additional parameters to override defaults
        
        Returns:
            Response content as string
        """
        config = getattr(ModelConfig, task_type.upper(), ModelConfig.EXTRACTION)
        params = {**config, **kwargs}
        
        if response_format:
            params["response_format"] = response_format
        
        for attempt in range(max_retries):
            try:
                response = await acompletion(
                    messages=messages,
                    **params
                )
                return response.choices[0].message.content
            except Exception as e:
                if attempt == max_retries - 1:
                    raise Exception(f"LLM call failed after {max_retries} attempts: {str(e)}")
                continue
    
    @staticmethod
    def call_sync(
        messages: List[Dict[str, str]],
        task_type: str = "extraction",
        response_format: Optional[Dict[str, Any]] = None,
        max_retries: int = 3,
        **kwargs
    ) -> str:
        """
        Make a synchronous LLM call with automatic model routing
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            task_type: One of 'extraction', 'scoring', 'rewriting', 'coaching'
            response_format: Optional JSON schema for structured output
            max_retries: Number of retry attempts on failure
            **kwargs: Additional parameters to override defaults
        
        Returns:
            Response content as string
        """
        config = getattr(ModelConfig, task_type.upper(), ModelConfig.EXTRACTION)
        params = {**config, **kwargs}
        
        if response_format:
            params["response_format"] = response_format
        
        for attempt in range(max_retries):
            try:
                response = completion(
                    messages=messages,
                    **params
                )
                return response.choices[0].message.content
            except Exception as e:
                if attempt == max_retries - 1:
                    raise Exception(f"LLM call failed after {max_retries} attempts: {str(e)}")
                continue
    
    @staticmethod
    async def call_json(
        messages: List[Dict[str, str]],
        task_type: str = "extraction",
        max_retries: int = 3,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Make an async LLM call and parse response as JSON
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            task_type: One of 'extraction', 'scoring', 'rewriting', 'coaching'
            max_retries: Number of retry attempts on failure
            **kwargs: Additional parameters to override defaults
        
        Returns:
            Parsed JSON response as dict
        """
        response = await LLMWrapper.call(
            messages=messages,
            task_type=task_type,
            max_retries=max_retries,
            **kwargs
        )
        
        try:
            # Try to parse the response as JSON
            return json.loads(response)
        except json.JSONDecodeError:
            # If it fails, try to extract JSON from markdown code blocks
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
                return json.loads(json_str)
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
                return json.loads(json_str)
            else:
                raise ValueError(f"Failed to parse JSON from response: {response[:200]}...")
