import { inject, Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';

export interface AdminSummary {
  total_users: number;
  total_flagged_unreviewed: number;
  transaction_volume_this_month: number;
}

export interface AdminUser {
  id: number;
  username: string;
  email: string;
  date_joined: string;
  is_staff: boolean;
  account_count: number;
}

export interface FlaggedTransaction {
  id: string;
  transaction_id: string;
  username: string;
  user_id: number;
  merchant_name: string | null;
  amount: string;
  category: string | null;
  transaction_date: string;
  anomaly_score: number | null;
  reason: string | null;
  is_reviewed: boolean;
  created_at: string;
}

@Injectable({ providedIn: 'root' })
export class AdminApiService {
  private http = inject(HttpClient);
  private readonly apiUrl = environment.djangoApiUrl;

  getSummary(): Observable<AdminSummary> {
    return this.http.get<AdminSummary>(`${this.apiUrl}/admin/summary/`);
  }

  getUsers(): Observable<AdminUser[]> {
    return this.http.get<AdminUser[]>(`${this.apiUrl}/admin/users/`);
  }

  getFlaggedTransactions(): Observable<FlaggedTransaction[]> {
    return this.http.get<FlaggedTransaction[]>(
      `${this.apiUrl}/admin/flagged-transactions/`,
    );
  }

  reviewFlag(id: string, isReviewed = true): Observable<FlaggedTransaction> {
    return this.http.patch<FlaggedTransaction>(
      `${this.apiUrl}/admin/flagged-transactions/${id}/review/`,
      { is_reviewed: isReviewed },
    );
  }
}
