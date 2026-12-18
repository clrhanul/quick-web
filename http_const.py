"""HTTP status and header constants used by quick-web."""

from http import HTTPStatus

HTTP_FORBIDDEN = HTTPStatus.FORBIDDEN
HTTP_NOT_FOUND = HTTPStatus.NOT_FOUND

CONTENT_TYPE_HEADER = "Content-Type"
ERROR_CONTENT_TYPE = "text/html;charset=utf-8"
