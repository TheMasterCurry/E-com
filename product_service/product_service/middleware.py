from django.http import HttpRequest


class AllowProductServiceMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest):
        if request.get_host() == "product_service:8001":
            request.META["HTTP_HOST"] = "product_service"
        return self.get_response(request)
