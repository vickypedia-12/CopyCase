from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any, ClassVar, Annotated
from datetime import datetime, UTC
from bson import ObjectId

class PyObjectId(str):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return str(v)

    @classmethod
    def __get_pydantic_core_schema__(cls, _source_type, _handler):
        from pydantic_core import core_schema
        
        return core_schema.union_schema([
            core_schema.is_instance_schema(ObjectId),
            core_schema.chain_schema([
                core_schema.str_schema(),
                core_schema.no_info_plain_validator_function(cls.validate),
            ]),
        ])


class DocumentBase(BaseModel):
    title: str
    content: str
    file_type: Optional[str] = None


class DocumentCreate(DocumentBase):
    pass


class DocumentResponse(DocumentBase):
    id: PyObjectId = Field(alias="_id")
    file_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        json_encoders={
            ObjectId: str,
            datetime: lambda dt: dt.isoformat()
        }
    )


class SimilarityDetail(BaseModel):
    source_start: int
    source_end: int
    target_start: int
    target_end: int 
    source_text: Optional[str] = None
    target_text: Optional[str] = None
    similarity_score: float


class ComparisonResultBase(BaseModel):
    source_document_id: str
    target_document_id: str
    similarity_score: float
    algorithm_used: str


class ComparisonResultCreate(ComparisonResultBase):
    similarity_details: List[SimilarityDetail] = []


class ComparisonResultResponse(ComparisonResultBase):
    id: PyObjectId = Field(alias="_id")
    created_at: datetime
    similarity_details: List[SimilarityDetail] = []
    source_document_title: Optional[str] = None
    target_document_title: Optional[str] = None

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        json_encoders={
            ObjectId: str,
            datetime: lambda dt: dt.isoformat()
        }
    )
        

class PlagiarismCheckRequest(BaseModel):
    source_document_id: Optional[str] = None
    target_document_ids: List[str] = []
    algorithm: str = "cosine_similarity"
    content: Optional[str] = None
    title: Optional[str] = None


class PlagiarismCheckResponse(BaseModel):
    results: List[Dict[str, Any]]
    message: str