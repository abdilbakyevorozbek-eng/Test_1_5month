from django.utils import timezone
from rest_framework import serializers

from .models import Author, Book


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ["id", "name", "bio", "birth_date"]


class BookSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.name", read_only=True)

    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "author",
            "author_name",
            "publication_date",
            "pages",
            "isbn",
            "created_at",
        ]
        read_only_fields = ["created_at"]

    def validate_title(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError("Название книги должно содержать минимум 2 символа.")
        return cleaned

    def validate_publication_date(self, value):
        if value > timezone.now().date():
            raise serializers.ValidationError("Дата публикации не может быть в будущем.")
        return value

    def validate_pages(self, value: int) -> int:
        if value <= 0:
            raise serializers.ValidationError("Количество страниц должно быть больше 0.")
        return value

    def validate_isbn(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) not in (10, 13):
            raise serializers.ValidationError("ISBN должен содержать 10 или 13 символов.")
        return cleaned