import uuid

from django.contrib.auth.models import User
from django.db import models


# NOTE: Every model below sets `managed = False` because these tables were
# created directly in Supabase (via SQL Editor), not through Django
# migrations. Django will read/write them but must never create/alter/drop
# them. UUID primary keys use `default=uuid.uuid4` so the ORM can INSERT rows
# (API POSTs + seed command) with a client-generated UUID; this satisfies the
# column without conflicting with the DB's own gen_random_uuid() default.


class Account(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='accounts',
    )
    plaid_account_id = models.TextField(null=True, blank=True)
    account_name = models.TextField(null=True, blank=True)
    account_type = models.TextField(null=True, blank=True)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.TextField(default='USD')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'accounts'

    def __str__(self):
        return f'{self.account_name} ({self.id})'


class Transaction(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    account = models.ForeignKey(
        Account,
        on_delete=models.CASCADE,
        db_column='account_id',
        related_name='transactions',
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    merchant_name = models.TextField(null=True, blank=True)
    category = models.TextField(null=True, blank=True)
    transaction_date = models.DateField()
    raw_data = models.JSONField(null=True, blank=True)
    is_flagged = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'transactions'

    def __str__(self):
        return f'{self.merchant_name} - {self.amount}'


class TransactionEmbedding(models.Model):
    # transaction_id is both PK and FK (shared primary key / one-to-one).
    transaction = models.OneToOneField(
        Transaction,
        on_delete=models.CASCADE,
        primary_key=True,
        db_column='transaction_id',
        related_name='embedding',
    )
    # vector(384) is mapped as TextField for now (interim); a dedicated
    # pgvector field can replace this in the FastAPI/AI phase.
    embedding = models.TextField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'transaction_embeddings'


class Budget(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='budgets',
    )
    category = models.TextField()
    monthly_limit = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'budgets'

    def __str__(self):
        return f'{self.category} - {self.monthly_limit}'


class Goal(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='goals',
    )
    goal_name = models.TextField(null=True, blank=True)
    target_amount = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    target_date = models.DateField(null=True, blank=True)
    current_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'goals'

    def __str__(self):
        return self.goal_name or str(self.id)


class AnomalyFlag(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    transaction = models.ForeignKey(
        Transaction,
        on_delete=models.CASCADE,
        db_column='transaction_id',
        related_name='anomaly_flags',
    )
    # `numeric` with no precision -> FloatField (unbounded ML score).
    anomaly_score = models.FloatField(null=True, blank=True)
    reason = models.TextField(null=True, blank=True)
    is_reviewed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'anomaly_flags'


class ChatSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='chat_sessions',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    # last_active is maintained by a DB trigger on chat_messages insert, so it
    # is left as a plain (nullable) column here rather than auto_now.
    last_active = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'chat_sessions'


class ChatMessage(models.Model):
    ROLE_CHOICES = [
        ('user', 'user'),
        ('assistant', 'assistant'),
        ('tool', 'tool'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        db_column='session_id',
        related_name='messages',
    )
    role = models.TextField(choices=ROLE_CHOICES)
    content = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'chat_messages'


class RagDocument(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source = models.TextField(null=True, blank=True)
    chunk_text = models.TextField(null=True, blank=True)
    # vector(384) mapped as TextField for now (see TransactionEmbedding note).
    embedding = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'rag_documents'
