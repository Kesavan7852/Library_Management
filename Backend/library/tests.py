from datetime import timedelta
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from .models import Author, Book, Member, BorrowRecord
from .services import BorrowingService

@override_settings(LIBRARY_LOAN_PERIOD_DAYS=7, LIBRARY_MAX_ACTIVE_BORROWS_PER_MEMBER=1)
class BorrowingServiceTests(TestCase):
    def setUp(self):
        self.author = Author.objects.create(name="Test Author")
        self.book = Book.objects.create(title="Test Book", isbn="TEST-001", author=self.author)
        self.book2 = Book.objects.create(title="Second Book", isbn="TEST-002", author=self.author)
        self.member = Member.objects.create(name="Test Member", email="member@example.com")

    def test_borrow_marks_book_unavailable_and_sets_due_date(self):
        record = BorrowingService.borrow(book_id=self.book.id, member_id=self.member.id)
        self.book.refresh_from_db()
        self.assertFalse(self.book.available)
        self.assertEqual(record.due_date, timezone.localdate() + timedelta(days=7))
        self.assertEqual(record.status, BorrowRecord.Status.ACTIVE)

    def test_cannot_borrow_already_borrowed_book(self):
        BorrowingService.borrow(book_id=self.book.id, member_id=self.member.id)
        with self.assertRaises(ValidationError):
            BorrowingService.borrow(book_id=self.book.id, member_id=self.member.id)

    def test_member_active_borrow_limit_is_enforced(self):
        BorrowingService.borrow(book_id=self.book.id, member_id=self.member.id)
        with self.assertRaises(ValidationError):
            BorrowingService.borrow(book_id=self.book2.id, member_id=self.member.id)

    def test_return_makes_book_available(self):
        record = BorrowingService.borrow(book_id=self.book.id, member_id=self.member.id)
        returned = BorrowingService.return_book(borrow_id=record.id)
        self.book.refresh_from_db()
        self.assertTrue(self.book.available)
        self.assertEqual(returned.status, BorrowRecord.Status.RETURNED)
        self.assertIsNotNone(returned.returned_at)
