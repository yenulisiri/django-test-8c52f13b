from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import UserProfile, Book, Librarian, Transaction
from datetime import date, timedelta

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.user_profile = UserProfile.objects.create(user=self.user)
        self.book = Book.objects.create(title="Clean Code", author="Robert Martin", isbn="1111111111", status='available', bookId=101)
        self.book2 = Book.objects.create(title="Refactoring", author="Martin Fowler", isbn="2222222222", status='available', bookId=202)
        self.librarian = Librarian.objects.create(name="Test Librarian", email="test@example.com")
        self.due_date = date.today() + timedelta(days=7)
        self.overdue_date = date.today() - timedelta(days=7)
        self.transaction = Transaction.objects.create(book=self.book2, user=self.user, dueDate=self.overdue_date, returnDate=None)

    def test_user_create(self):
        url = reverse('user-create')
        data = {'username': 'newuser', 'password': 'newpassword', 'email': 'new@example.com', 'first_name': 'First', 'last_name': 'Last'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 2)  # including setUp user
        new_user = User.objects.get(username='newuser')
        self.assertTrue(new_user.check_password('newpassword'))

    def test_book_list(self):
        url = reverse('book-list')
        self.client.force_authenticate(user=self.user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_book_detail(self):
        url = reverse('book-detail', kwargs={'pk': self.book.bookId})
        self.client.force_authenticate(user=self.user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Clean Code')

    def test_librarian_list(self):
        url = reverse('librarian-list')
        self.client.force_authenticate(user=self.user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_transaction_list_create(self):
        url = reverse('transaction-list')
        self.client.force_authenticate(user=self.user)
        data = {'book': self.book.bookId, 'dueDate': str(self.due_date)}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Transaction.objects.count(), 2)
        self.book.refresh_from_db()
        self.assertEqual(self.book.status, 'borrowed')

    def test_transaction_list_create_book_borrowed(self):
        url = reverse('transaction-list')
        self.client.force_authenticate(user=self.user)
        data = {'book': self.book.bookId, 'dueDate': str(self.due_date)}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        data = {'book': self.book.bookId, 'dueDate': str(self.due_date)}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Book is already borrowed", response.data["error"])

    def test_transaction_detail_update(self):
        transaction = Transaction.objects.create(book=self.book, user=self.user, dueDate=self.due_date)
        url = reverse('transaction-detail', kwargs={'pk': transaction.transactionId})
        self.client.force_authenticate(user=self.user)
        return_date = date.today()
        data = {'returnDate': str(return_date)}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        transaction.refresh_from_db()
        self.assertEqual(transaction.returnDate, return_date)
        self.assertEqual(transaction.book.status, 'available')
        self.assertEqual(transaction.fine, 0.0) # No fine because returned on time

    def test_transaction_detail_update_overdue(self):
        transaction = Transaction.objects.create(book=self.book2, user=self.user, dueDate=self.overdue_date)
        url = reverse('transaction-detail', kwargs={'pk': transaction.transactionId})
        self.client.force_authenticate(user=self.user)
        return_date = date.today()
        data = {'returnDate': str(return_date)}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        transaction.refresh_from_db()
        self.assertEqual(transaction.returnDate, return_date)
        self.assertEqual(transaction.book.status, 'available')
        self.assertEqual(transaction.fine, 7.0) # Fine of 7.0 because returned 7 days late

    def test_book_search(self):
        url = reverse('book-search')
        self.client.force_authenticate(user=self.user)
        response = self.client.get(url, {'q': 'Clean'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Clean Code')

    def test_overdue_books_report(self):
        url = reverse('overdue-report')
        self.client.force_authenticate(user=self.user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1) # Should only be one overdue book
        self.assertEqual(response.data[0]["book"], self.book2.bookId) #Check that the overdue book is book2.

    def test_available_books_report(self):
        url = reverse('available-report')
        self.client.force_authenticate(user=self.user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2) # Should only be two available books

    def test_userprofile_create(self):
        url = reverse('userprofile-create')
        self.client.force_authenticate(user=self.user)
        data = {'user': self.user.id}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(UserProfile.objects.count(), 2)