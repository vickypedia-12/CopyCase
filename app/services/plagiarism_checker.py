from typing import List, Dict, Tuple, Any, Optional
from datetime import datetime, UTC
from bson import ObjectId

from app.models.database import get_sync_database
from app.services.similarity import SimilarityChecker

class PlagiarismChecker:
    @staticmethod
    async def check_document_against_others(
        source_doc_id: str,
        target_doc_ids: List[str],
        algorithm: str = "cosine_similarity"
    ) -> List[Dict[str,Any]]:
        results = []
        db = get_sync_database()
        documents = db.documents
        comparison_results = db.comparison_results

        source_doc = documents.find_one({"_id": ObjectId(source_doc_id)})
        if not source_doc:
            raise ValueError(f"Source Document with ID {source_doc_id} not found")
        
        source_content = source_doc.get("content")
        for target_id in target_doc_ids:
            target_oid = ObjectId(target_id)
            if source_doc_id == target_id:
                continue

            target_doc = documents.find_one({"_id": target_oid})
            if not target_doc:
                continue

            similarity, details = SimilarityChecker.calculateSimilarity(
                source_content, target_doc["content"], algorithm
                )
            comparison_result = {
                "source_document_id": source_doc_id,
                "target_document_id": target_id,
                "similarity_score": similarity,
                "algorithm_used": algorithm,
                "created_at": datetime.now(UTC)(),
                "similarity_details": details
            }
            inserted_id = comparison_results.insert_one(comparison_result).inserted_id
            
            result_dict = {
                "_id": str(inserted_id),
                "source_document_id": source_doc_id,
                "source_document_title": source_doc["title"],
                "target_document_id": target_id,
                "target_document_title": target_doc["title"],
                "similarity_score": similarity,
                "algorithm_used": algorithm,
                "similarity_details": details
            }
            results.append(result_dict)
        return results
    
    @staticmethod
    async def check_text_against_database(
        content: str,
        title: Optional[str] = "New Document",
        algorithm: str = "cosine_similarity"
    ) -> List[Dict[str, Any]]:
        results = []

        db = get_sync_database()
        documents = db.documents
        comparison_results = db.comparison_results
        
        new_doc = {
            "title": title,
            "content": content,
            "file_type": "text",
            "created_at": datetime.now(UTC)(),
            "updated_at": datetime.now(UTC)()
        }
        
        new_doc_id = documents.insert_one(new_doc).inserted_id
        
        existing_docs = list(documents.find({"_id": {"$ne": new_doc_id}}))

        for target_doc in existing_docs:
            similarity, details = SimilarityChecker.calculate_similarity(
                content, target_doc["content"], algorithm
            )
        
            comparison_result = {
                "source_document_id": str(new_doc_id),
                "target_document_id": str(target_doc["_id"]),
                "similarity_score": similarity,
                "algorithm_used": algorithm,
                "created_at": datetime.now(UTC)(),
                "similarity_details": details
            }
            

            inserted_id = comparison_results.insert_one(comparison_result).inserted_id

            result_dict = {
                "_id": str(inserted_id),
                "source_document_id": str(new_doc_id),
                "source_document_title": new_doc["title"],
                "target_document_id": str(target_doc["_id"]),
                "target_document_title": target_doc["title"],
                "similarity_score": similarity,
                "algorithm_used": algorithm,
                "similarity_details": details
            }
            results.append(result_dict)
        
        return results