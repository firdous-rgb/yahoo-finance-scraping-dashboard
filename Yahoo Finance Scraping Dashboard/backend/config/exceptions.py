"""
Global JSON exception handler for DRF.

Ensures ALL errors — both DRF-raised and unexpected Python exceptions —
are returned as clean JSON: ``{"detail": "human readable message"}``.
Raw tracebacks are NEVER sent to clients.
"""

import logging

from django.core.exceptions import PermissionDenied
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc: Exception, context: dict) -> Response | None:
    """
    Drop-in replacement for DRF's default exception handler.

    Behaviour
    ---------
    * DRF exceptions (ValidationError, PermissionDenied, etc.):
      Delegates to DRF's handler first, then normalises the response body
      to ``{"detail": "..."}``.
    * Django's Http404 / PermissionDenied:
      Converts to 404 / 403 JSON responses.
    * Any other unhandled exception:
      Returns ``{"detail": "Internal server error"}`` with HTTP 500
      and logs the full traceback server-side only.
    """

    # ----------------------------------------------------------------
    # Let DRF handle its own known exception types first
    # ----------------------------------------------------------------
    response = drf_exception_handler(exc, context)

    if response is not None:
        # Normalise whatever DRF put in response.data to {"detail": "..."}
        data = response.data

        if isinstance(data, dict):
            # DRF often puts errors under 'detail', 'non_field_errors', or
            # field-name keys for ValidationError. Flatten to a single string.
            if "detail" in data:
                detail = str(data["detail"])
            else:
                # Flatten nested dict/list errors into a readable sentence
                parts = []
                for key, value in data.items():
                    if isinstance(value, list):
                        parts.append(f"{key}: {', '.join(str(v) for v in value)}")
                    else:
                        parts.append(f"{key}: {value}")
                detail = " | ".join(parts) if parts else str(data)
        elif isinstance(data, list):
            detail = " | ".join(str(item) for item in data)
        else:
            detail = str(data)

        response.data = {"detail": detail}
        return response

    # ----------------------------------------------------------------
    # Handle Django built-ins that DRF doesn't convert
    # ----------------------------------------------------------------
    if isinstance(exc, Http404):
        return Response(
            {"detail": "The requested resource was not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    if isinstance(exc, PermissionDenied):
        return Response(
            {"detail": "You do not have permission to perform this action."},
            status=status.HTTP_403_FORBIDDEN,
        )

    # ----------------------------------------------------------------
    # Unhandled exception — log full traceback, return 500
    # ----------------------------------------------------------------
    view = context.get("view")
    logger.error(
        "Unhandled exception in view %s: %s",
        view.__class__.__name__ if view else "unknown",
        exc,
        exc_info=True,  # logs full traceback to server log only
    )

    return Response(
        {"detail": "An internal server error occurred. Please try again later."},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
