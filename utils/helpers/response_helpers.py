"""
Helper functions for creating standardized API responses.
"""

from typing import Dict, Any, Optional


def create_success_response(
    message: str = "Success",
    data: Optional[Dict[str, Any]] = None,
    **kwargs
) -> Dict[str, Any]:
    """Create a standardized success response"""
    response = {
        'status': 'success',
        'message': message
    }
    
    if data is not None:
        response['data'] = data
    
    # Add any additional fields
    response.update(kwargs)
    
    return response


def create_error_response(
    message: str = "An error occurred",
    error_code: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Create a standardized error response"""
    response = {
        'status': 'error',
        'message': message
    }
    
    if error_code:
        response['error_code'] = error_code
    
    if details:
        response['details'] = details
    
    return response


def create_validation_error_response(
    field: str,
    message: str = "Validation error"
) -> Dict[str, Any]:
    """Create a validation error response"""
    return create_error_response(
        message=f"Validation error: {field}",
        error_code="VALIDATION_ERROR",
        details={'field': field, 'message': message}
    )


def create_not_found_response(
    resource: str = "Resource"
) -> Dict[str, Any]:
    """Create a not found error response"""
    return create_error_response(
        message=f"{resource} not found",
        error_code="NOT_FOUND"
    )


def create_unauthorized_response(
    message: str = "Unauthorized access"
) -> Dict[str, Any]:
    """Create an unauthorized error response"""
    return create_error_response(
        message=message,
        error_code="UNAUTHORIZED"
    )




