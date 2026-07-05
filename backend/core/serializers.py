from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Account, AnomalyFlag, Budget, Goal, Transaction


class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = [
            'id',
            'plaid_account_id',
            'account_name',
            'account_type',
            'balance',
            'currency',
            'created_at',
        ]
        # `user` is intentionally excluded: it is set server-side from the
        # authenticated request, never from client input.
        read_only_fields = ['id', 'created_at']


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = [
            'id',
            'account',
            'amount',
            'merchant_name',
            'category',
            'transaction_date',
            'raw_data',
            'is_flagged',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def validate_account(self, account):
        # Prevent attaching a transaction to another user's account.
        request = self.context.get('request')
        if request is not None and account.user_id != request.user.id:
            raise serializers.ValidationError(
                'You do not own the specified account.'
            )
        return account


class BudgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Budget
        fields = [
            'id',
            'category',
            'monthly_limit',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class GoalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Goal
        fields = [
            'id',
            'goal_name',
            'target_amount',
            'target_date',
            'current_amount',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


# --- Admin (ops panel) serializers: cross-user, read-mostly ---

class AdminUserSerializer(serializers.ModelSerializer):
    account_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'date_joined', 'is_staff', 'account_count']


class AdminFlaggedTransactionSerializer(serializers.ModelSerializer):
    transaction_id = serializers.UUIDField(read_only=True)
    username = serializers.CharField(source='transaction.account.user.username', read_only=True)
    user_id = serializers.IntegerField(source='transaction.account.user_id', read_only=True)
    merchant_name = serializers.CharField(source='transaction.merchant_name', read_only=True, allow_null=True)
    amount = serializers.DecimalField(source='transaction.amount', max_digits=12, decimal_places=2, read_only=True)
    category = serializers.CharField(source='transaction.category', read_only=True, allow_null=True)
    transaction_date = serializers.DateField(source='transaction.transaction_date', read_only=True)

    class Meta:
        model = AnomalyFlag
        fields = [
            'id', 'transaction_id', 'username', 'user_id', 'merchant_name',
            'amount', 'category', 'transaction_date', 'anomaly_score', 'reason',
            'is_reviewed', 'created_at',
        ]
