"""
RAG (Retrieval-Augmented Generation) System
Uses embeddings to find relevant resume sections and generates answers
"""

import os
from typing import Dict, List
import numpy as np
from openai import OpenAI
from groq import Groq
from guardrails import Guardrails
from sklearn.metrics.pairwise import cosine_similarity

# Initialize clients
openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
groq_client = Groq(api_key=os.getenv('GROQ_API_KEY'))


class RAGSystem:
    """RAG system for generating answers from resume data"""
    
    @staticmethod
    async def generate_embeddings(chunks: List[str]) -> np.ndarray:
        """Generate embeddings for resume chunks"""
        try:
            response = openai_client.embeddings.create(
                model='text-embedding-3-small',  # Cheaper and faster
                input=chunks,
            )
            
            embeddings = [item.embedding for item in response.data]
            return np.array(embeddings)
        except Exception as e:
            print(f"Error generating embeddings: {e}")
            raise Exception('Failed to generate embeddings')
    
    @staticmethod
    async def generate_query_embedding(query: str) -> np.ndarray:
        """Generate embedding for query"""
        try:
            response = openai_client.embeddings.create(
                model='text-embedding-3-small',
                input=query,
            )
            
            return np.array(response.data[0].embedding)
        except Exception as e:
            print(f"Error generating query embedding: {e}")
            raise Exception('Failed to generate query embedding')
    
    @staticmethod
    def cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors"""
        if vec_a.shape != vec_b.shape:
            raise ValueError('Vectors must have the same shape')
        
        # Reshape for sklearn
        vec_a = vec_a.reshape(1, -1)
        vec_b = vec_b.reshape(1, -1)
        
        return cosine_similarity(vec_a, vec_b)[0][0]
    
    @staticmethod
    async def retrieve_relevant_chunks(
        query: str,
        resume_data: Dict,
        top_k: int = 3
    ) -> List[str]:
        """Retrieve relevant chunks based on query"""
        try:
            chunks = resume_data['chunks']
            
            # Generate embeddings
            chunk_embeddings = await RAGSystem.generate_embeddings(chunks)
            query_embedding = await RAGSystem.generate_query_embedding(query)
            
            # Calculate similarities
            similarities = []
            for i, chunk_embedding in enumerate(chunk_embeddings):
                similarity = RAGSystem.cosine_similarity(query_embedding, chunk_embedding)
                similarities.append({
                    'chunk': chunks[i],
                    'similarity': similarity,
                    'index': i,
                })
            
            # Sort by similarity and get top K
            top_chunks = sorted(
                similarities,
                key=lambda x: x['similarity'],
                reverse=True
            )[:top_k]
            
            # Filter by minimum similarity threshold
            filtered_chunks = [
                item['chunk']
                for item in top_chunks
                if item['similarity'] > 0.3
            ]
            
            return filtered_chunks
        except Exception as e:
            print(f"Error retrieving chunks: {e}")
            # Fallback: return first few chunks
            return resume_data['chunks'][:top_k]
    
    @staticmethod
    async def generate_answer(query: str, resume_data: Dict) -> Dict:
        """Generate answer using RAG"""
        # Check guardrails
        guardrail_check = Guardrails.check_input(query)
        if not guardrail_check['allowed']:
            return {
                'answer': guardrail_check.get('reason', 'Invalid request.'),
                'sources': [],
                'confidence': 0.0,
            }
        
        # Retrieve relevant chunks
        relevant_chunks = await RAGSystem.retrieve_relevant_chunks(query, resume_data)
        
        if not relevant_chunks:
            return {
                'answer': (
                    "I couldn't find relevant information in the resume to answer your question. "
                    "Please try asking about the candidate's experience, skills, education, or projects."
                ),
                'sources': [],
                'confidence': 0.0,
            }
        
        # Build context from relevant chunks
        context = '\n\n'.join(relevant_chunks)
        
        # Generate answer using Groq (fast and free)
        try:
            system_prompt = (
                "You are a helpful assistant that answers questions about a candidate's resume. "
                "You MUST only use information from the provided resume context. "
                "If the information is not in the resume, say 'This information is not available in the resume.' "
                "Be concise, professional, and accurate. "
                "Do not make up or infer information that is not explicitly stated in the resume."
            )
            
            user_prompt = f"""Resume Context:
{context}

Question: {query}

Answer based ONLY on the resume context above:"""
            
            completion = groq_client.chat.completions.create(
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_prompt},
                ],
                model='llama-3.1-8b-instant',  # Fast and free
                temperature=0.3,
                max_tokens=500,
            )
            
            answer = completion.choices[0].message.content or 'Unable to generate answer.'
            
            # Sanitize response
            answer = Guardrails.sanitize_response(answer, query)
            
            # Calculate confidence based on number of relevant chunks
            confidence = min(len(relevant_chunks) / 3, 1.0)
            
            return {
                'answer': answer,
                'sources': relevant_chunks,
                'confidence': confidence,
            }
        except Exception as e:
            print(f"Error generating answer: {e}")
            return {
                'answer': 'I encountered an error while generating an answer. Please try again.',
                'sources': [],
                'confidence': 0.0,
            }
