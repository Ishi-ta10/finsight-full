// Shared API types. Note: Django REST Framework serializes DecimalField values
// as strings by default, so monetary fields are typed as `string` and parsed
// with parseFloat() in the UI.

export interface Account {
  id: string;
  plaid_account_id: string | null;
  account_name: string | null;
  account_type: string | null;
  balance: string;
  currency: string;
  created_at: string;
}

export interface Transaction {
  id: string;
  account: string;
  amount: string;
  merchant_name: string | null;
  category: string | null;
  transaction_date: string;
  raw_data: Record<string, unknown> | null;
  is_flagged: boolean;
  created_at: string;
}

export interface Budget {
  id: string;
  category: string;
  monthly_limit: string;
  created_at: string;
}

export interface Goal {
  id: string;
  goal_name: string | null;
  target_amount: string | null;
  target_date: string | null;
  current_amount: string;
  created_at: string;
}

export interface AuthUser {
  id: number;
  username: string;
}

export interface FlaggedTransaction {
  transaction_id: string;
  amount: number;
  merchant_name: string | null;
  category: string | null;
  anomaly_score: number;
  reason: string;
}
