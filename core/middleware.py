from blog.models import Author, AnonymousAuthor

class AuthorAuthenticationMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        author_id = request.session.get("author_id")

        if author_id:
            try:
                request.author = Author.objects.get(id=author_id)
            except Author.DoesNotExist:
                request.author = AnonymousAuthor()
        else:
            request.author = AnonymousAuthor()

        return self.get_response(request)
