from django.conf import settings
from django.db import models
from django.utils import timezone

class Author(models.Model):
    name = models.CharField(max_length=160)
    email = models.EmailField(blank=True, null=True, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name

class Book(models.Model):
    title = models.CharField(max_length=240)
    isbn = models.CharField(max_length=20, unique=True)
    available = models.BooleanField(default=True)
    author = models.ForeignKey(Author, on_delete=models.PROTECT, related_name="books")
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"{self.title} ({self.isbn})"

class Member(models.Model):
    name = models.CharField(max_length=160)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=30, blank=True)
    # Optional link to a Django login account. Member registration is separate from staff/admin accounts.
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                null=True, blank=True, related_name="library_member")
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name

class BorrowRecord(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        RETURNED = "RETURNED", "Returned"
        OVERDUE = "OVERDUE", "Overdue"
    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name="borrow_records")
    member = models.ForeignKey(Member, on_delete=models.PROTECT, related_name="borrow_records")
    borrowed_at = models.DateField(default=timezone.localdate)
    due_date = models.DateField()
    returned_at = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def effective_status(self):
        if self.status == self.Status.ACTIVE and self.due_date < timezone.localdate():
            return self.Status.OVERDUE
        return self.status
