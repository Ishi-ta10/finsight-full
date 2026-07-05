import { Component, inject, signal } from '@angular/core';
import { CurrencyPipe, DatePipe, DecimalPipe } from '@angular/common';
import { MatTableModule } from '@angular/material/table';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSnackBar } from '@angular/material/snack-bar';
import {
  AdminApiService,
  FlaggedTransaction,
} from '../../core/services/admin-api.service';

@Component({
  selector: 'app-flagged-list',
  imports: [
    CurrencyPipe,
    DatePipe,
    DecimalPipe,
    MatTableModule,
    MatButtonModule,
    MatProgressSpinnerModule,
  ],
  templateUrl: './flagged-list.component.html',
  styleUrl: './flagged-list.component.scss',
})
export class FlaggedListComponent {
  private api = inject(AdminApiService);
  private snackBar = inject(MatSnackBar);

  readonly loading = signal(true);
  readonly error = signal<string | null>(null);
  readonly flags = signal<FlaggedTransaction[]>([]);
  readonly reviewingId = signal<string | null>(null);

  readonly displayedColumns = [
    'user',
    'merchant',
    'amount',
    'category',
    'date',
    'score',
    'reason',
    'status',
    'action',
  ];

  constructor() {
    this.load();
  }

  load(): void {
    this.loading.set(true);
    this.api.getFlaggedTransactions().subscribe({
      next: (list) => {
        this.flags.set(list);
        this.loading.set(false);
      },
      error: () => {
        this.error.set('Failed to load flagged transactions.');
        this.loading.set(false);
      },
    });
  }

  markReviewed(flag: FlaggedTransaction): void {
    this.reviewingId.set(flag.id);
    this.api.reviewFlag(flag.id, true).subscribe({
      next: (updated) => {
        this.flags.update((list) =>
          list.map((f) => (f.id === updated.id ? updated : f)),
        );
        this.reviewingId.set(null);
        this.snackBar.open('Marked as reviewed.', 'Dismiss', { duration: 2500 });
      },
      error: () => {
        this.reviewingId.set(null);
        this.snackBar.open('Failed to update flag.', 'Dismiss', { duration: 3000 });
      },
    });
  }
}
