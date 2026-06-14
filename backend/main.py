from fastapi import FastAPI
from pydantic import BaseModel
from rag.retrieval import vector_search,generate_embeddings,reranker
from rag.prompting import get_context_structure,get_prompt
from rag.models import load_embed_model,load_rerank_model
from rag.generation import generate_groq,generate_qwen
from rag.query_processing import preprocess_query
from db.db import connect_db
from db.utils import get_collection
from pathlib import Path
import logging 
import os
from fastapi import HTTPException
from dotenv import load_dotenv
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware



load_dotenv()

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

formatter = logging.Formatter(
    "%(asctime)s - %(levelname)s - %(message)s"
)
logger.propagate = False
# Print INFO, WARNING, ERROR to console
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

# Save only ERROR and above to file
Path('logging').mkdir(exist_ok=True)
file_handler = logging.FileHandler("logging/main.log")
file_handler.setLevel(logging.ERROR)
file_handler.setFormatter(formatter)

if not logger.handlers:
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)



MODEL_EMBED = None
MODEL_RERANK = None
MAX_TRY = 3
CLIENT = None
COLLECTION = None




@asynccontextmanager
async def lifespan(app: FastAPI):
    global MODEL_EMBED 
    global MODEL_RERANK 
    global CLIENT 
    global COLLECTION 

    for retry in range(MAX_TRY):
        try:
            if CLIENT is None:
                CLIENT = connect_db()
            COLLECTION = get_collection(
                client=CLIENT,
                name="rag"
            )
            break
        except Exception :
            logger.error(f'FAILED TO LOAD  DB RETRYING {retry+1}/{MAX_TRY}')
            if retry == MAX_TRY-1:
                logger.exception('DB FAILED TO LOAD')
                raise 

    for retry in range(MAX_TRY):
        try:
            model_embed =load_embed_model()
            model_rerank = load_rerank_model()
            MODEL_EMBED = model_embed
            MODEL_RERANK = model_rerank
            break
        except Exception :
            logger.error(f'FAILED TO LOAD  MODEL RETRYING {retry+1}/{MAX_TRY}')
            if retry == MAX_TRY-1:
                logger.exception('FAILED TO LOAD MODEL')
                raise RuntimeError('FAILED TO LOAD MODEL')
    yield
    if CLIENT:
        CLIENT.close()
        CLIENT = None
        MODEL_EMBED = None
        MODEL_RERANK = None
        COLLECTION = None


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.getenv('FRONTEND_URL')
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# =====================================
# RETRIEVAL PIPELINE
# =====================================

def retrieve_context(query,past_answers=None,past_questions=None):
    try:
        query_vector = generate_embeddings(
            model=MODEL_EMBED,
            texts=query
        )
        query_vector = query_vector.reshape(-1)
        
        retrieval_chunks = vector_search(
            query=query,
            query_vector=query_vector,
            num_return=20,
            collection=COLLECTION
        )

        k_chunks = reranker(
            model=MODEL_RERANK,
            query=query,
            retrieval_chunks=retrieval_chunks,
            k=5
        )

        context = get_context_structure(
            chunks=k_chunks,
            past_answers=past_answers,
            past_questions=past_questions
        )

        prompt = get_prompt(
            context=context,
            query=query
        )

        return prompt, k_chunks
    except Exception :
        logger.exception('CONTEXT RETRIEVAL FAILED')
        raise RuntimeError(f'CONTEXT RETRIEVAL FAILED')

class Message(BaseModel):
    role : str
    content : str
    
class ChatRequest(BaseModel):
    messages : list[Message]
    
    
@app.post("/chat")
async def message(req:ChatRequest):
  
    if req.messages:
        if req.messages[-1].role == 'user' and req.messages[-1].content.strip():
            user_query = req.messages[-1].content
            past_queries = [req.messages[i].content  for i in range(len(req.messages)-1) if req.messages[i].role == 'user']
            past_answers = [req.messages[i].content  for i in range(len(req.messages)-1) if req.messages[i].role == 'assistant']
        else:
            logger.error('INVALID USER MESSAGE')
            raise HTTPException(
                status_code=400,
                detail="INVALID USER MESSAGE"
            )
    else:
        logger.error('MESSAGE IS EMPTY')
        raise HTTPException(
            status_code=400,
            detail="MESSAGE IS EMPTY"
        )
    
    query = preprocess_query(user_query)
    prompt, _ = retrieve_context(query=query,past_answers=past_answers,past_questions=past_queries)

    try:
        answer = generate_groq(prompt)

        return {'response' : answer}
    except Exception:
        try:
            logger.exception(
                "GROQ FAILED FALLING BACK TO QWEN"
            )
            answer = generate_qwen(prompt)

            return {'response' : answer}
        except Exception :
            logger.exception('BOTH GROQ AND QWEN FAILED')
            raise RuntimeError(f'BOTH GROQ AND QWEN FAILED ') 
        
        

