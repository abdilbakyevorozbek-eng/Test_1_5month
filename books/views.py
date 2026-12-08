from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .models import Author, Book
from .serializers import AuthorSerializer, BookSerializer


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filterset_fields = ["birth_date"]
    search_fields = ["name", "bio"]
    ordering_fields = ["id", "name", "birth_date"]

    @extend_schema(
        summary="Список книг конкретного автора",
        description="Возвращает все книги выбранного автора с поддержкой поиска по названию и пагинации.",
        parameters=[
            OpenApiParameter(
                name="search",
                description="Поиск по названию книги",
                required=False,
                type=str,
            )
        ],
    )
    @action(detail=True, methods=["get"], url_path="books")
    def books(self, request, pk=None):
        author = self.get_object()
        queryset = Book.objects.filter(author=author).select_related("author")

        search_query = request.query_params.get("search")
        if search_query:
            queryset = queryset.filter(title__icontains=search_query.strip())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = BookSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = BookSerializer(queryset, many=True)
        return Response(serializer.data)


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.select_related("author").all()
    serializer_class = BookSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filterset_fields = ["author", "publication_date"]
    search_fields = ["title", "isbn"]
    ordering_fields = ["id", "title", "publication_date", "pages", "created_at"]