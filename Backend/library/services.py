from datetime import timedelta
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError, NotFound
from .models import Book, Member, BorrowRecord

class BorrowingService:
    @staticmethod
    @transaction.atomic
    def borrow(*, book_id: int, member_id: int) -> BorrowRecord:
        try:
            book = Book.objects.select_for_update().get(pk=book_id)
        except Book.DoesNotExist:
            raise NotFound("Book not found.")
        try:
            member = Member.objects.get(pk=member_id)
        except Member.DoesNotExist:
            raise NotFound("Member not found.")

        if not book.available:
            raise ValidationError({"book": "This book is already borrowed."})

        active_count = BorrowRecord.objects.filter(
            member=member, status=BorrowRecord.Status.ACTIVE
        ).count()
        maximum = settings.LIBRARY_MAX_ACTIVE_BORROWS_PER_MEMBER
        if active_count >= maximum:
            raise ValidationError({"member": f"Member has reached the active borrowing limit ({maximum})."})

        today = timezone.localdate()
        record = BorrowRecord.objects.create(
            book=book, member=member, borrowed_at=today,
            due_date=today + timedelta(days=settings.LIBRARY_LOAN_PERIOD_DAYS),
            status=BorrowRecord.Status.ACTIVE,
        )
        book.available = False
        book.save(update_fields=["available"])
        return record

    @staticmethod
    @transaction.atomic
    def return_book(*, borrow_id: int) -> BorrowRecord:
        try:
            record = BorrowRecord.objects.select_for_update().select_related("book").get(pk=borrow_id)
        except BorrowRecord.DoesNotExist:
            raise NotFound("Borrow record not found.")
        if record.returned_at is not None or record.status == BorrowRecord.Status.RETURNED:
            raise ValidationError({"borrow": "This borrowing record has already been returned."})

        record.returned_at = timezone.localdate()
        record.status = BorrowRecord.Status.RETURNED
        record.save(update_fields=["returned_at", "status"])
        record.book.available = True
        record.book.save(update_fields=["available"])
        return record
