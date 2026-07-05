import random
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from core.models import Account, Budget, Goal, Transaction

TEST_USERNAME = 'testuser'
TEST_PASSWORD = 'testpass123'
TEST_EMAIL = 'testuser@example.com'

# category -> (merchants, min_amount, max_amount, current_month_count, history_count)
CATEGORY_PLAN = {
    'groceries': (['Whole Foods Market', "Trader Joe's", 'Safeway', 'Costco'], 20, 120, 5, 6),
    'dining': (['Starbucks', 'Chipotle', 'Olive Garden', 'Local Diner'], 15, 80, 4, 5),
    'transport': (['Uber', 'Shell Gas Station', 'Lyft', 'Metro Transit'], 10, 60, 3, 5),
    'subscriptions': (['Netflix', 'Spotify', 'Disney+', 'iCloud'], 5, 20, 3, 3),
    'entertainment': (['AMC Theatres', 'Steam', 'Concert Tickets', 'City Bowling'], 10, 70, 3, 4),
    'utilities': (['City Power & Light', 'Water Works', 'Comcast', 'Gas Company'], 40, 150, 2, 4),
}

# Deliberate outliers far outside the normal range for their category, so
# Isolation Forest has real anomalies to catch. Dated within the last ~2 weeks.
OUTLIERS = [
    ('Luxury Steakhouse', 'dining', Decimal('1500.00')),
    ('Warehouse Bulk Buy', 'groceries', Decimal('1100.00')),
    ('Airport Car Service', 'transport', Decimal('1300.00')),
]

# category -> monthly_limit. Chosen so several categories are clearly OVER
# budget for the current month (groceries, dining, entertainment) and others
# comfortably under, to exercise the Budgets page and the budget tool.
BUDGET_LIMITS = {
    'groceries': Decimal('200.00'),
    'dining': Decimal('150.00'),
    'transport': Decimal('150.00'),
    'subscriptions': Decimal('60.00'),
    'entertainment': Decimal('100.00'),
    'utilities': Decimal('400.00'),
}


class Command(BaseCommand):
    help = 'Seed a rich, realistic dataset (transactions, budgets, goal) for ML/testing.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--username', default=TEST_USERNAME,
            help='Username to seed data for (created if it does not exist).',
        )
        parser.add_argument('--email', default=TEST_EMAIL)
        parser.add_argument('--password', default=TEST_PASSWORD)

    def handle(self, *args, **options):
        user = self._get_user(options['username'], options['email'], options['password'])
        account = self._get_account(user)
        self._seed_transactions(account)
        self._seed_budgets(user)
        self._seed_goal(user)
        self.stdout.write(self.style.SUCCESS('Seed complete.'))

    def _get_user(self, username, email, password):
        user, created = User.objects.get_or_create(
            username=username, defaults={'email': email},
        )
        if created:
            user.set_password(password)
            user.save()
            self.stdout.write(self.style.SUCCESS(
                f'Created user "{username}" (password: {password}).'
            ))
        else:
            self.stdout.write(f'User "{username}" already exists; reusing it.')
        return user

    def _get_account(self, user):
        account, created = Account.objects.get_or_create(
            user=user, account_name='FinSight Checking',
            defaults={
                'account_type': 'checking',
                'balance': Decimal('4200.00'),
                'currency': 'USD',
                'plaid_account_id': 'sandbox-checking-001',
            },
        )
        self.stdout.write(
            f'{"Created" if created else "Reusing"} account "{account.account_name}".'
        )
        return account

    def _seed_transactions(self, account):
        # Idempotent reseed: clear only THIS account's transactions.
        deleted, _ = Transaction.objects.filter(account=account).delete()
        if deleted:
            self.stdout.write(f'Cleared {deleted} existing transaction(s).')

        today = date.today()
        month_start = today.replace(day=1)
        days_into_month = (today - month_start).days  # 0..27+

        normal_count = 0
        for category, (merchants, lo, hi, cur_n, hist_n) in CATEGORY_PLAN.items():
            # Current-month transactions (drive the Budgets page + "this month").
            for _ in range(cur_n):
                txn_date = month_start + timedelta(days=random.randint(0, days_into_month))
                self._make_txn(account, merchants, category, lo, hi, txn_date)
                normal_count += 1
            # Older history (prior ~2 months) for anomaly-detection context.
            for _ in range(hist_n):
                txn_date = month_start - timedelta(days=random.randint(1, 75))
                self._make_txn(account, merchants, category, lo, hi, txn_date)
                normal_count += 1

        for merchant, category, amount in OUTLIERS:
            Transaction.objects.create(
                account=account, amount=amount, merchant_name=merchant,
                category=category,
                transaction_date=today - timedelta(days=random.randint(1, 14)),
                raw_data={'source': 'seed', 'outlier': True, 'iso_currency_code': 'USD'},
                is_flagged=False,
            )

        total = normal_count + len(OUTLIERS)
        self.stdout.write(self.style.SUCCESS(
            f'Created {normal_count} normal + {len(OUTLIERS)} outlier transactions '
            f'({total} total).'
        ))

    def _make_txn(self, account, merchants, category, lo, hi, txn_date):
        amount = Decimal(str(round(random.uniform(lo, hi), 2)))
        Transaction.objects.create(
            account=account, amount=amount, merchant_name=random.choice(merchants),
            category=category, transaction_date=txn_date,
            raw_data={'source': 'seed', 'iso_currency_code': 'USD'},
            is_flagged=False,
        )

    def _seed_budgets(self, user):
        deleted, _ = Budget.objects.filter(user=user).delete()
        if deleted:
            self.stdout.write(f'Cleared {deleted} existing budget(s).')
        for category, limit in BUDGET_LIMITS.items():
            Budget.objects.create(user=user, category=category, monthly_limit=limit)
        self.stdout.write(self.style.SUCCESS(f'Created {len(BUDGET_LIMITS)} budgets.'))

    def _seed_goal(self, user):
        deleted, _ = Goal.objects.filter(user=user).delete()
        if deleted:
            self.stdout.write(f'Cleared {deleted} existing goal(s).')
        Goal.objects.create(
            user=user, goal_name='Emergency Fund',
            target_amount=Decimal('5000.00'),
            current_amount=Decimal('1250.00'),
            target_date=date.today() + timedelta(days=300),
        )
        self.stdout.write(self.style.SUCCESS('Created 1 goal (Emergency Fund).'))
