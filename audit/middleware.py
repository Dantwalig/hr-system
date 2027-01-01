from contextvars import ContextVar

current_request = ContextVar("current_request", default=None)


def audit_middleware(get_response):
    def middleware(request):
        token = current_request.set(request)
        try:
            return get_response(request)
        finally:
            current_request.reset(token)

    return middleware
