import { Component, OnInit } from '@angular/core';
import { LeakDetectionService, Stats, TrendPoint } from '../../services/leak-detection.service';

@Component({
  selector: 'app-dashboard',
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.scss']
})
export class DashboardComponent implements OnInit {
  stats: Stats | null = null;
  trend: TrendPoint[] = [];
  loading = true;

  constructor(private leakService: LeakDetectionService) {}

  ngOnInit(): void {
    this.loadStats();
    this.loadTrend();
  }

  loadStats(): void {
    this.leakService.getStats().subscribe({
      next: (data) => { this.stats = data; this.loading = false; },
      error: (err) => console.error('Failed to load stats', err)
    });
  }

  loadTrend(): void {
    this.leakService.getTrend().subscribe({
      next: (data) => this.trend = data,
      error: (err) => console.error('Failed to load trend', err)
    });
  }

  triggerDetection(): void {
    this.leakService.triggerDetection().subscribe({
      next: (res) => { alert(res.message); this.loadStats(); },
      error: (err) => console.error('Detection failed', err)
    });
  }
}
