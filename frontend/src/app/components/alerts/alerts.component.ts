import { Component, OnInit } from '@angular/core';
import { LeakDetectionService, Alert } from '../../services/leak-detection.service';

@Component({
  selector: 'app-alerts',
  templateUrl: './alerts.component.html',
  styleUrls: ['./alerts.component.scss']
})
export class AlertsComponent implements OnInit {
  alerts: Alert[] = [];
  loading = true;
  filter: string = 'ALL';

  constructor(private leakService: LeakDetectionService) {}

  ngOnInit(): void {
    this.loadAlerts();
  }

  loadAlerts(): void {
    this.leakService.getAlerts().subscribe({
      next: (data) => { this.alerts = data; this.loading = false; },
      error: (err) => console.error('Error loading alerts', err)
    });
  }

  resolveAlert(id: number): void {
    this.leakService.resolveAlert(id).subscribe({
      next: () => this.loadAlerts(),
      error: (err) => console.error('Error resolving alert', err)
    });
  }

  get filteredAlerts(): Alert[] {
    if (this.filter === 'ALL') return this.alerts;
    if (this.filter === 'OPEN') return this.alerts.filter(a => !a.resolved);
    return this.alerts.filter(a => a.severity === this.filter);
  }

  getSeverityClass(severity: string): string {
    return severity.toLowerCase();
  }
}
