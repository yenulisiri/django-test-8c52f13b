from django.urls import path
from . import views

urlpatterns = [
    path('users/', views.UserCreate.as_view(), name='user-create'),
    path('userprofiles/', views.UserProfileCreate.as_view(), name='userprofile-create'),
    path('books/', views.BookList.as_view(), name='book-list'),
    path('books/<int:pk>/', views.BookDetail.as_view(), name='book-detail'),
    path('librarians/', views.LibrarianList.as_view(), name='librarian-list'),
    path('librarians/<int:pk>/', views.LibrarianDetail.as_view(), name='librarian-detail'),
    path('transactions/', views.TransactionList.as_view(), name='transaction-list'),
    path('transactions/<int:pk>/', views.TransactionDetail.as_view(), name='transaction-detail'),
    path('books/search/', views.BookSearch.as_view(), name='book-search'),
    path('reports/overdue/', views.OverdueBooksReport.as_view(), name='overdue-report'),
    path('reports/available/', views.AvailableBooksReport.as_view(), name='available-report'),
]