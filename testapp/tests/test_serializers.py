from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import UserProfile, Book, Librarian, Transaction
from testapp.serializers import UserSerializer, UserProfileSerializer, BookSerializer, LibrarianSerializer, TransactionSerializer
from datetime import date, timedelta

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.book = Book.objects.create(title="Test Book", author="Test Author", isbn="1234567890")
        self.librarian = Librarian.objects.create(name="Test Librarian", email="test@example.com")
        self.due_date = date.today() + timedelta(days=7)

    def test_user_serializer_valid_data(self):
        data = {'username': 'newuser', 'password': 'newpassword', 'email': 'new@example.com', 'first_name': 'First', 'last_name': 'Last'}
        serializer = UserSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        user = serializer.save()
        self.assertEqual(user.username, 'newuser')
        self.assertTrue(user.check_password('newpassword'))

    def test_user_serializer_invalid_data(self):
        data = {'username': '', 'password': 'newpassword', 'email': 'new@example.com'} # Missing first_name/last_name for example
        serializer = UserSerializer(data=data)
        self.assertFalse(serializer.is_valid())

    def test_userprofile_serializer_valid_data(self):
        data = {'user': self.user.id}
        serializer = UserProfileSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        user_profile = serializer.save()
        self.assertEqual(user_profile.user, self.user)

    def test_book_serializer_valid_data(self):
        data = {'title': 'New Book', 'author': 'New Author', 'isbn': '0987654321'}
        serializer = BookSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        book = serializer.save()
        self.assertEqual(book.title, 'New Book')

    def test_book_serializer_invalid_data(self):
        data = {'title': 'New Book', 'author': 'New Author', 'isbn': '123'}
        serializer = BookSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('isbn', serializer.errors)

    def test_librarian_serializer_valid_data(self):
        data = {'name': 'Another Librarian', 'email': 'another@example.com'}
        serializer = LibrarianSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        librarian = serializer.save()
        self.assertEqual(librarian.name, 'Another Librarian')

    def test_transaction_serializer_valid_data(self):
        data = {'book': self.book.bookId, 'user': self.user.id, 'dueDate': self.due_date}
        serializer = TransactionSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_transaction_serializer_invalid_data(self):
        data = {'book': self.book.bookId, 'user': self.user.id}  # Missing dueDate
        serializer = TransactionSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('dueDate', serializer.errors)