from rest_framework import serializers
from .models import Author, Book, Member, BorrowRecord

class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ["id", "name", "email", "created_at"]
        read_only_fields = ["id", "created_at"]

class BookSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.name", read_only=True)
    class Meta:
        model = Book
        fields = ["id", "title", "isbn", "available", "author", "author_name", "created_at"]
        read_only_fields = ["id", "available", "created_at"]

class MemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = Member
        fields = ["id", "name", "email", "phone", "created_at"]
        read_only_fields = ["id", "created_at"]

class BorrowRecordSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source="book.title", read_only=True)
    member_name = serializers.CharField(source="member.name", read_only=True)
    effective_status = serializers.CharField(read_only=True)
    class Meta:
        model = BorrowRecord
        fields = ["id", "book", "book_title", "member", "member_name", "borrowed_at",
                  "due_date", "returned_at", "status", "effective_status"]
        read_only_fields = ["id", "borrowed_at", "due_date", "returned_at", "status"]
