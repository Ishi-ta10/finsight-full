from django.contrib.auth.models import User
from django.db.models import Count, Sum
from django.utils import timezone
from rest_framework import generics, permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Account, AnomalyFlag, Budget, Goal, Transaction
from .serializers import (
    AccountSerializer,
    AdminFlaggedTransactionSerializer,
    AdminUserSerializer,
    BudgetSerializer,
    GoalSerializer,
    TransactionSerializer,
)


class AccountViewSet(viewsets.ModelViewSet):
    serializer_class = AccountSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Account.objects.filter(user=self.request.user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class TransactionViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Transactions have no user_id column; scope via the owning account.
        return (
            Transaction.objects
            .filter(account__user=self.request.user)
            .order_by('-transaction_date', '-created_at')
        )


class BudgetViewSet(viewsets.ModelViewSet):
    serializer_class = BudgetSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Budget.objects.filter(user=self.request.user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class GoalViewSet(viewsets.ModelViewSet):
    serializer_class = GoalSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Goal.objects.filter(user=self.request.user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class MeView(APIView):
    """Return the authenticated user's id, username, and staff flag."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response({
            "id": request.user.id,
            "username": request.user.username,
            "is_staff": request.user.is_staff,
        })


# --- Admin-only (is_staff) endpoints: cross-user views for the ops panel ---

class AdminUserListView(generics.ListAPIView):
    permission_classes = [permissions.IsAdminUser]
    serializer_class = AdminUserSerializer

    def get_queryset(self):
        return User.objects.annotate(account_count=Count("accounts")).order_by("id")


class AdminSummaryView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        month_start = timezone.now().date().replace(day=1)
        volume = (
            Transaction.objects.filter(transaction_date__gte=month_start)
            .aggregate(total=Sum("amount"))["total"]
            or 0
        )
        return Response({
            "total_users": User.objects.count(),
            "total_flagged_unreviewed": AnomalyFlag.objects.filter(is_reviewed=False).count(),
            "transaction_volume_this_month": volume,
        })


class AdminFlaggedTransactionListView(generics.ListAPIView):
    permission_classes = [permissions.IsAdminUser]
    serializer_class = AdminFlaggedTransactionSerializer

    def get_queryset(self):
        return (
            AnomalyFlag.objects.select_related(
                "transaction", "transaction__account", "transaction__account__user"
            ).order_by("-created_at")
        )


class AdminFlaggedTransactionReviewView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def patch(self, request, pk):
        try:
            flag = AnomalyFlag.objects.get(pk=pk)
        except AnomalyFlag.DoesNotExist:
            return Response({"detail": "Not found."}, status=404)
        flag.is_reviewed = bool(request.data.get("is_reviewed", True))
        flag.save(update_fields=["is_reviewed"])
        return Response(AdminFlaggedTransactionSerializer(flag).data)
