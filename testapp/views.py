from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Book, Librarian, Transaction, UserProfile
from .serializers import BookSerializer, LibrarianSerializer, TransactionSerializer, UserSerializer, UserProfileSerializer
from django.shortcuts import get_object_or_404
from django.db.models import Q
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings

class UserCreate(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

class UserProfileCreate(generics.CreateAPIView):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer

class BookList(generics.ListCreateAPIView):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class BookDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class LibrarianList(generics.ListCreateAPIView):
    queryset = Librarian.objects.all()
    serializer_class = LibrarianSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class LibrarianDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Librarian.objects.all()
    serializer_class = LibrarianSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class TransactionList(generics.ListCreateAPIView):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        book = get_object_or_404(Book, pk=serializer.validated_data['book'].bookId)
        if book.status == 'borrowed':
            return Response({"error": "Book is already borrowed"}, status=status.HTTP_400_BAD_REQUEST)

        serializer.validated_data['user'] = request.user
        self.perform_create(serializer)

        book.status = 'borrowed'
        book.save()

        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

class TransactionDetail(generics.RetrieveUpdateAPIView):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)

        return_date = serializer.validated_data.get('returnDate', None)

        if return_date:
            instance.returnDate = return_date
            instance.calculate_fine()
            instance.book.status = 'available'
            instance.book.save()
            instance.save()

            if instance.returnDate > instance.dueDate:
                subject = 'Overdue Book Notification'
                message = f'Your book "{instance.book.title}" was returned late. Your fine is ${instance.fine}.'
                email_from = settings.EMAIL_HOST_USER
                recipient_list = [instance.user.email]
                send_mail(subject, message, email_from, recipient_list)

        self.perform_update(serializer)

        if getattr(instance, '_prefetched_objects_cache', None):
            instance._prefetched_objects_cache = {}

        return Response(serializer.data)

class BookSearch(APIView):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get(self, request):
        query = request.query_params.get('q', '')
        books = Book.objects.filter(
            Q(title__icontains=query) |
            Q(author__icontains=query) |
            Q(isbn__icontains=query)
        )
        serializer = BookSerializer(books, many=True)
        return Response(serializer.data)

class OverdueBooksReport(APIView):
    permission_classes = [permissions.IsAuthenticated] #Restrict to librarian or admin only in production

    def get(self, request):
        from datetime import date

        overdue_transactions = Transaction.objects.filter(
            dueDate__lt=date.today(),
            returnDate__isnull=True
        )

        serializer = TransactionSerializer(overdue_transactions, many=True)
        return Response(serializer.data)

class AvailableBooksReport(APIView):
    permission_classes = [permissions.IsAuthenticated] #Restrict to librarian or admin only in production

    def get(self, request):
        available_books = Book.objects.filter(status='available')
        serializer = BookSerializer(available_books, many=True)
        return Response(serializer.data)