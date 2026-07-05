from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from .views import (
    AccountViewSet,
    AdminFlaggedTransactionListView,
    AdminFlaggedTransactionReviewView,
    AdminSummaryView,
    AdminUserListView,
    BudgetViewSet,
    GoalViewSet,
    MeView,
    TransactionViewSet,
)

router = DefaultRouter()
router.register(r'accounts', AccountViewSet, basename='account')
router.register(r'transactions', TransactionViewSet, basename='transaction')
router.register(r'budgets', BudgetViewSet, basename='budget')
router.register(r'goals', GoalViewSet, basename='goal')

urlpatterns = [
    # Token login: POST username/password -> {"token": "..."}
    path('auth/login/', obtain_auth_token, name='api_login'),
    path('auth/me/', MeView.as_view(), name='api_me'),
    # Admin-only (is_staff) cross-user endpoints for the ops panel.
    path('admin/summary/', AdminSummaryView.as_view(), name='admin_summary'),
    path('admin/users/', AdminUserListView.as_view(), name='admin_users'),
    path('admin/flagged-transactions/', AdminFlaggedTransactionListView.as_view(), name='admin_flagged'),
    path('admin/flagged-transactions/<uuid:pk>/review/', AdminFlaggedTransactionReviewView.as_view(), name='admin_flag_review'),
    path('', include(router.urls)),
]
