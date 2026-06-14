import numpy as np
from weaviate.classes.query import HybridFusion
from weaviate.classes.query import MetadataQuery
import logging
from pathlib import Path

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
file_handler = logging.FileHandler("logging/retrieval.log")
file_handler.setLevel(logging.ERROR)
file_handler.setFormatter(formatter)

if not logger.handlers:
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
# ===============================================
# EMBEDDING
# ===============================================
def generate_embeddings(model,texts,batch_size=30):
    logger.info("EMBEDDING STARTED")
    try:
        embeddings = model.encode(texts,chunk_size=512,
                            batch_size=batch_size,
                            normalize_embeddings=True
                            )
        if embeddings is None or len(embeddings) == 0:
            raise ValueError("EMBEDDING GENERATION FAILED")
        embeddings = np.array(embeddings,dtype=np.float32)
        logger.info("EMBEDDING COMPLETED")
        
        return embeddings
    except Exception :
        logger.exception("EMBEDDING FAILED")
        raise RuntimeError("EMBEDDING FAILED") 
    
# ===============================================
# VECTOR SEARCH 
# ===============================================
def vector_search(query,query_vector,collection,num_return=20):
    logger.info("SEARCH STARTED")
    try:
        chunks = []
        response = collection.query.hybrid(
            query=query,
            vector = query_vector,
            fusion_type=HybridFusion.RELATIVE_SCORE,
            return_metadata=MetadataQuery(score=True, 
                                        #   explain_score=True
                                          ),
            limit=num_return,
        )
        
        logger.info("HYBRID SEARCH ENDED")
        
        for o in response.objects:
            chunks.append((o.properties['chunk'],o.metadata.score))
        
        return chunks
    except Exception :
        logger.exception("SEARCH FAILED")
        raise RuntimeError("SEARCH FAILED ")
    
# ===============================================
# RERANKER
# ===============================================
# return (chunk,rerank_score,retrieval_score)
def reranker(model,query,retrieval_chunks,k=5,batch_size=10):
    
    logger.info("STARTED RERANKING")
    try :
        
        pairs = [(query,chunk) for chunk,_ in retrieval_chunks]
        reranked_scores = model.predict(pairs,batch_size=batch_size)
        
        if reranked_scores is None or len(reranked_scores) ==0:
            raise ValueError("RERANKER GENERATION FAILED ")
        
               
        reranked_retrieval = [{'chunk':chunk,
                               'rerank_score' : reranked_score,
                               'retrieval_score' : retrieval_score} 
                              for (chunk,retrieval_score),reranked_score in zip(retrieval_chunks,reranked_scores)]
        

        reranked_retrieval.sort(key= lambda x: x['rerank_score'] , reverse=True)
        logger.info("FINISHED RERANKING")
        return reranked_retrieval[:k]
    except Exception :
        logger.exception("RERANKING FAILED FALLING BACK TO SEARCH TOP K")
        
        retrieval_chunks = sorted(
            retrieval_chunks,
            key=lambda x: x[1],
            reverse=True
        )
        
        reranked_retrieval = [{'chunk':chunk,
                               'rerank_score':None,
                               'retrieval_score' :retrieval_score}
                              for chunk,retrieval_score in retrieval_chunks[:k]]
        
        return reranked_retrieval