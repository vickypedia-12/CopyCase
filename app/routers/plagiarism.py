from fastapi import APIRouter, HTTPException, File, UploadFile, Form, Query, Depends
from fastapi.responses import JSONResponse
from typing import List, Optional
import os
import shutil
from datetime import datetime, UTC
from bson import ObjectId
import traceback

from app.models.schemas import (
    DocumentCreate, DocumentResponse, ComparisonResultResponse, 
    PlagiarismCheckRequest, PlagiarismCheckResponse
)

from app.models.database import get_documents_collection, get_comparison_results_collection
from app.services.document_parser import DocumentParser
from app.services.plagiarism_checker import PlagiarismChecker

router = APIRouter(
    prefix="/plagiarism",
    tags=["plagiarism"],
    responses={404: {"description": "Not found"}},
)

UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR, exist_ok=True)
print(f"Upload directory: {os.path.abspath(UPLOAD_DIR)}")

@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None)
):
    """Upload a document for plagiarism checking"""
    try:
        # Create uploads directory if it doesn't exist
        upload_dir = os.path.join(os.getcwd(), "uploads")
        os.makedirs(upload_dir, exist_ok=True)
        
        print(f"Received file: {file.filename}, content_type: {file.content_type}")
        
        if not file.filename:
            raise ValueError("Uploaded file has no filename")
        
        # Create a unique filename
        timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
        original_filename = file.filename
        file_extension = os.path.splitext(original_filename)[1].lower()
        
        new_filename = f"{timestamp}_{original_filename}"
        file_path = os.path.join(upload_dir, new_filename)
        
        print(f"Saving to path: {file_path}")
        
        # Save the uploaded file
        content = await file.read()
        if len(content) == 0:
            raise ValueError("Uploaded file is empty")
            
        with open(file_path, "wb") as f:
            f.write(content)
            
        file_size = os.path.getsize(file_path)
        print(f"File saved. Size: {file_size} bytes")
        
        if file_size == 0:
            raise ValueError("Saved file is empty")
            
        # Set proper permissions
        os.chmod(file_path, 0o644)
        
        # Use filename as title if not provided
        if not title:
            title = os.path.splitext(original_filename)[0]
            
        # Parse the document
        content = DocumentParser.parse_document(file_path)
        
        # Safety check for content
        if content is None:
            content = "Failed to extract text content from document"
        
        # Prepare document data
        document_data = {
            "title": title,
            "content": content,
            "file_path": file_path,
            "file_type": file_extension[1:] if file_extension else "unknown",
            "created_at": datetime.now(UTC),
            "updated_at": datetime.now(UTC)
        }
        
        # Insert into database
        documents_collection = await get_documents_collection()
        result = await documents_collection.insert_one(document_data)
        
        created_document = await documents_collection.find_one({"_id": result.inserted_id})
        if created_document:
            created_document["_id"] = str(created_document["_id"])
            
        return created_document
        
    except Exception as e:
        import traceback
        print(f"Error in upload_document: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=400, detail=f"Error processing document: {str(e)}")

@router.post("/check", response_model=PlagiarismCheckResponse)
async def check_plagiarism(request: PlagiarismCheckRequest):
    """Check plagiarism between documents"""
    try:
        results = []
        
        if request.source_document_id:

            results = await PlagiarismChecker.check_document_against_others(
                source_doc_id=request.source_document_id,
                target_doc_ids=request.target_document_ids if request.target_document_ids else [], 
                algorithm=request.algorithm
            )
        elif request.content:
            results = await PlagiarismChecker.check_text_against_database(
                content=request.content,
                title=request.title,
                algorithm=request.algorithm
            )
        else:
            raise HTTPException(status_code=400, detail="Either source_document_id or content must be provided")
            
        return PlagiarismCheckResponse(
            results=results,
            message=f"Plagiarism check completed. Found {len(results)} comparison results."
        )
        
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error during plagiarism check: {str(e)}")

@router.get("/documents", response_model=List[DocumentResponse])
async def get_documents(skip: int = 0, limit: int = 100):
    """Get all documents in the database"""
    documents_collection = await get_documents_collection()
    documents = await documents_collection.find().skip(skip).limit(limit).to_list(limit)
    
    for doc in documents:
        doc["_id"] = str(doc["_id"])
        
    return documents

@router.get("/documents/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str):
    """Get a specific document by ID"""
    try:
        documents_collection = await get_documents_collection()
        document = await documents_collection.find_one({"_id": ObjectId(document_id)})
        
        if document is None:
            raise HTTPException(status_code=404, detail="Document not found")
            
        document["_id"] = str(document["_id"])
        
        return document
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid document ID: {str(e)}")

@router.get("/results", response_model=List[ComparisonResultResponse])
async def get_comparison_results(
    document_id: Optional[str] = None,
    min_similarity: Optional[float] = 0.7,
    skip: int = 0, 
    limit: int = 100
):
    """Get plagiarism comparison results"""
    try:
        comparison_results_collection = await get_comparison_results_collection()
        
        # Build query
        query = {"similarity_score": {"$gte": min_similarity}}
        if document_id:
            query["$or"] = [
                {"source_document_id": document_id},
                {"target_document_id": document_id}
            ]
            
        results = await comparison_results_collection.find(query).sort("similarity_score", -1).skip(skip).limit(limit).to_list(limit)
        
        for result in results:
            result["_id"] = str(result["_id"])
            
        return results
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error retrieving results: {str(e)}")

@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document and its associated comparison results"""
    try:
        doc_id = ObjectId(document_id)
        
        documents_collection = await get_documents_collection()
        comparison_results_collection = await get_comparison_results_collection()

        document = await documents_collection.find_one({"_id": doc_id})
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
            

        delete_result = await documents_collection.delete_one({"_id": doc_id})

        await comparison_results_collection.delete_many({
            "$or": [
                {"source_document_id": document_id},
                {"target_document_id": document_id}
            ]
        })
        
        if "file_path" in document and document["file_path"] and os.path.exists(document["file_path"]):
            try:
                os.remove(document["file_path"])
            except:
                pass
        
        return {"message": f"Document {document_id} has been deleted"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error deleting document: {str(e)}")