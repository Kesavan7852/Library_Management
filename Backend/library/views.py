
from django.conf import settings
from django.db.models import Q

from rest_framework import viewsets, status, mixins
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Author, Book, Member, BorrowRecord
from .serializers import (
    AuthorSerializer,
    BookSerializer,
    MemberSerializer,
    BorrowRecordSerializer
)
from .services import BorrowingService


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all().order_by("name")
    serializer_class = AuthorSerializer
    search_fields = ["name", "email"]
    ordering_fields = ["name", "created_at"]


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.select_related(
        "author"
    ).all().order_by("title")

    serializer_class = BookSerializer
    search_fields = ["title", "isbn", "author__name"]
    ordering_fields = ["title", "created_at", "available"]

    def get_queryset(self):
        qs = super().get_queryset()

        available = self.request.query_params.get("available")

        if available is not None:
            if available.lower() not in ("true", "false"):
                from rest_framework.exceptions import ValidationError

                raise ValidationError({
                    "available": "Use true or false."
                })

            qs = qs.filter(
                available=available.lower() == "true"
            )

        return qs


class MemberViewSet(viewsets.ModelViewSet):
    queryset = Member.objects.all().order_by("name")
    serializer_class = MemberSerializer
    search_fields = ["name", "email"]
    ordering_fields = ["name", "created_at"]

    @action(detail=True, methods=["get"], url_path="borrows")
    def borrows(self, request, pk=None):
        member = self.get_object()

        records = BorrowRecord.objects.filter(
            member=member
        ).select_related(
            "book", "member"
        ).order_by("-borrowed_at")

        return Response(
            BorrowRecordSerializer(records, many=True).data
        )


# UPDATED: Added ListModelMixin to support GET requests
class BorrowViewSet(
    mixins.ListModelMixin,
    viewsets.GenericViewSet
):
    queryset = BorrowRecord.objects.select_related(
        "book", "member"
    ).all().order_by("-borrowed_at")

    serializer_class = BorrowRecordSerializer

    # POST /api/borrows/
    def create(self, request):
        from rest_framework import serializers

        class BorrowInput(serializers.Serializer):
            book = serializers.IntegerField(min_value=1)
            member = serializers.IntegerField(min_value=1)

        payload = BorrowInput(data=request.data)
        payload.is_valid(raise_exception=True)

        record = BorrowingService.borrow(
            book_id=payload.validated_data["book"],
            member_id=payload.validated_data["member"]
        )

        return Response(
            self.get_serializer(record).data,
            status=status.HTTP_201_CREATED
        )

    # PUT /api/borrows/{id}/return/
    @action(detail=True, methods=["put"], url_path="return")
    def return_book(self, request, pk=None):
        record = BorrowingService.return_book(
            borrow_id=int(pk)
        )

        return Response(
            self.get_serializer(record).data
        )


class InfoView(APIView):
    permission_classes = []

    def get(self, request):
        return Response({
            "name": settings.APP_NAME,
            "version": settings.APP_VERSION
        })
