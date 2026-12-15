from django.contrib.auth import views as auth_views
from django.urls import path

from .views import (
    DashboardView,
    LowStockListView,
    ProductCreateView,
    ProductDetailView,
    ProductListView,
    StockMovementCreateView,
    StockMovementListView,
    chatbot_ask,
    chatbot_page,
    ProductUpdateView,
    ProductDeleteView,
    SalesReportView,
    stock_report_pdf,
)

app_name = 'inventory'

urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),
    path(
        'login/',
        auth_views.LoginView.as_view(template_name='inventory/login.html'),
        name='login',
    ),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='inventory/password_reset.html'
        ),
        name='password_reset',
    ),
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='inventory/password_reset_done.html'
        ),
        name='password_reset_done',
    ),
    path(
        'password-reset/confirm/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='inventory/password_reset_confirm.html'
        ),
        name='password_reset_confirm',
    ),
    path(
        'password-reset/complete/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='inventory/password_reset_complete.html'
        ),
        name='password_reset_complete',
    ),
    path('products/', ProductListView.as_view(), name='product_list'),
    path('products/add/', ProductCreateView.as_view(), name='product_add'),
    path('products/<int:pk>/', ProductDetailView.as_view(), name='product_detail'),
    path('movements/', StockMovementListView.as_view(), name='movement_list'),
    path('movements/add/', StockMovementCreateView.as_view(), name='movement_add'),
    path('alerts/', LowStockListView.as_view(), name='alerts'),
    path('chatbot/', chatbot_page, name='chatbot'),
    path('chatbot/ask/', chatbot_ask, name='chatbot_ask'),
    path('products/<int:pk>/edit/', ProductUpdateView.as_view(), name='product_edit'),
    path('products/<int:pk>/delete/', ProductDeleteView.as_view(), name='product_delete'),
    path('sales-report/', SalesReportView.as_view(), name='sales_report'),
    path('stock-report/pdf/', stock_report_pdf, name='stock_report_pdf'),
]
