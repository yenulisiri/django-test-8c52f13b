from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import UserProfile, Book, Librarian, Transaction
from datetime import date, timedelta

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.user_profile = UserProfile.objects.create(user=self.user)

    def test_user_profile_creation(self):
        self.assertEqual(str(self.user_profile), 'testuser')

    def test_book_creation(self):
        book = Book.objects.create(title="Test Book", author="Test Author", isbn="1234567890")
        self.assertEqual(str(book), "Test Book")
        self.assertEqual(book.status, 'available')

    def test_book_isbn_validation(self):
        with self.assertRaises(ValidationError) as context:
            Book.objects.create(title="Invalid Book", author="Author", isbn="123")
        self.assertTrue('isbn' in context.exception.message_dict)

    def test_book_update_status(self):
        book = Book.objects.create(title="Test Book", author="Test Author", isbn="1234567890")
        book.update_status('borrowed')
        self.assertEqual(book.status, 'borrowed')

        with self.assertRaises(ValueError):
            book.update_status('invalid')

    def test_librarian_creation(self):
        librarian = Librarian.objects.create(name="Test Librarian", email="test@test.com")
        self.assertEqual(str(librarian), "Test Librarian")

    def test_transaction_creation(self):
        book = Book.objects.create(title="Test Book", author="Test Author", isbn="1234567890")
        due_date = date.today() + timedelta(days=7)
        transaction = Transaction.objects.create(book=book, user=self.user, dueDate=due_date)
        self.assertIn("Transaction ID:", str(transaction))

    def test_transaction_calculate_fine(self):
        book = Book.objects.create(title="Test Book", author="Test Author", isbn="1234567890")
        due_date = date.today() - timedelta(days=7)
        return_date = date.today()
        transaction = Transaction.objects.create(book=book, user=self.user, dueDate=due_date, returnDate=return_date)
        fine = transaction.calculate_fine()
        self.assertEqual(fine, 7.0)
        self.assertEqual(transaction.fine, 7.0)

    def test_transaction_calculate_fine_no_fine(self):
        book = Book.objects.create(title="Test Book", author="Test Author", isbn="1234567890")
        due_date = date.today() + timedelta(days=7)
        return_date = date.today()
        transaction = Transaction.objects.create(book=book, user=self.user, dueDate=due_date, returnDate=return_date)
        fine = transaction.calculate_fine()
        self.assertEqual(fine, 0.0)
        self.assertEqual(transaction.fine, 0.0)