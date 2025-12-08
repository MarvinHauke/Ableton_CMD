"""
JSON-RPC 2.0 parser and serializer

Implements the JSON-RPC 2.0 specification for simple, language-agnostic communication.
Specification: https://www.jsonrpc.org/specification
"""

import json
from enum import IntEnum
from typing import Any, Optional, Union

from pydantic import BaseModel, Field, field_validator


class ErrorCode(IntEnum):
    """Standard JSON-RPC 2.0 error codes"""

    PARSE_ERROR = -32700
    INVALID_REQUEST = -32600
    METHOD_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603

    # Server error range: -32000 to -32099
    SERVER_ERROR = -32000


class JSONRPCError(BaseModel):
    """JSON-RPC 2.0 error object"""

    code: int
    message: str
    data: Optional[Any] = None

    @classmethod
    def parse_error(cls, message: str = "Parse error") -> "JSONRPCError":
        """Create a parse error"""
        return cls(code=ErrorCode.PARSE_ERROR, message=message)

    @classmethod
    def invalid_request(cls, message: str = "Invalid Request") -> "JSONRPCError":
        """Create an invalid request error"""
        return cls(code=ErrorCode.INVALID_REQUEST, message=message)

    @classmethod
    def method_not_found(cls, method: str) -> "JSONRPCError":
        """Create a method not found error"""
        return cls(code=ErrorCode.METHOD_NOT_FOUND, message=f"Method not found: {method}")

    @classmethod
    def invalid_params(cls, message: str = "Invalid params") -> "JSONRPCError":
        """Create an invalid params error"""
        return cls(code=ErrorCode.INVALID_PARAMS, message=message)

    @classmethod
    def internal_error(cls, message: str = "Internal error") -> "JSONRPCError":
        """Create an internal error"""
        return cls(code=ErrorCode.INTERNAL_ERROR, message=message)

    @classmethod
    def server_error(cls, message: str, code: int = ErrorCode.SERVER_ERROR) -> "JSONRPCError":
        """Create a server error"""
        if not (-32099 <= code <= -32000):
            code = ErrorCode.SERVER_ERROR
        return cls(code=code, message=message)


class JSONRPCRequest(BaseModel):
    """JSON-RPC 2.0 request"""

    jsonrpc: str = Field(default="2.0", pattern="^2\\.0$")
    method: str
    params: Optional[Union[dict, list]] = None
    id: Optional[Union[str, int]] = None

    @field_validator("method")
    @classmethod
    def validate_method(cls, v: str) -> str:
        """Validate method name"""
        if not v or v.startswith("rpc."):
            raise ValueError("Invalid method name")
        return v

    def is_notification(self) -> bool:
        """Check if this is a notification (no response expected)"""
        return self.id is None

    def to_json(self) -> str:
        """Serialize to JSON string"""
        return self.model_dump_json(exclude_none=True)


class JSONRPCResponse(BaseModel):
    """JSON-RPC 2.0 response"""

    jsonrpc: str = Field(default="2.0", pattern="^2\\.0$")
    result: Optional[Any] = None
    error: Optional[JSONRPCError] = None
    id: Union[str, int, None]

    @field_validator("result", "error")
    @classmethod
    def validate_result_or_error(cls, v: Any, info) -> Any:
        """Ensure either result or error is present, but not both"""
        # This validator runs for both result and error fields
        # We need to check the entire model after both fields are set
        return v

    def model_post_init(self, __context: Any) -> None:
        """Post-initialization validation"""
        # Ensure exactly one of result or error is present
        if (self.result is None) == (self.error is None):
            raise ValueError("Response must have either result or error, not both")

    def is_error(self) -> bool:
        """Check if this is an error response"""
        return self.error is not None

    def to_json(self) -> str:
        """Serialize to JSON string"""
        return self.model_dump_json(exclude_none=True)

    @classmethod
    def success(cls, result: Any, request_id: Union[str, int]) -> "JSONRPCResponse":
        """Create a success response"""
        return cls(result=result, id=request_id)

    @classmethod
    def error_response(cls, error: JSONRPCError, request_id: Union[str, int, None] = None) -> "JSONRPCResponse":
        """Create an error response"""
        return cls(error=error, id=request_id)


class JSONRPCParser:
    """Parser for JSON-RPC 2.0 messages"""

    @staticmethod
    def parse_request(data: str) -> JSONRPCRequest:
        """
        Parse a JSON-RPC request from string

        Args:
            data: JSON string containing the request

        Returns:
            Parsed JSONRPCRequest

        Raises:
            ValueError: If parsing fails
        """
        try:
            obj = json.loads(data)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON: {e}")

        try:
            return JSONRPCRequest(**obj)
        except Exception as e:
            raise ValueError(f"Invalid JSON-RPC request: {e}")

    @staticmethod
    def parse_response(data: str) -> JSONRPCResponse:
        """
        Parse a JSON-RPC response from string

        Args:
            data: JSON string containing the response

        Returns:
            Parsed JSONRPCResponse

        Raises:
            ValueError: If parsing fails
        """
        try:
            obj = json.loads(data)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON: {e}")

        try:
            return JSONRPCResponse(**obj)
        except Exception as e:
            raise ValueError(f"Invalid JSON-RPC response: {e}")

    @staticmethod
    def create_notification(method: str, params: Optional[Union[dict, list]] = None) -> JSONRPCRequest:
        """
        Create a notification (request without id - no response expected)

        Args:
            method: The method name
            params: Optional parameters

        Returns:
            JSONRPCRequest configured as a notification
        """
        return JSONRPCRequest(method=method, params=params, id=None)

    @staticmethod
    def create_request(method: str, params: Optional[Union[dict, list]] = None, request_id: Union[str, int] = 1) -> JSONRPCRequest:
        """
        Create a request

        Args:
            method: The method name
            params: Optional parameters
            request_id: Request ID for matching with response

        Returns:
            JSONRPCRequest
        """
        return JSONRPCRequest(method=method, params=params, id=request_id)
