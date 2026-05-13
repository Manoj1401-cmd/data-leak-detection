import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

export interface Alert {
  id: number;
  username: string;
  source: string;
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  type: string;
  description: string;
  resolved: boolean;
  detected_at: string;
}

export interface Stats {
  open_alerts: number;
  alerts_today: number;
  by_severity: { [key: string]: number };
  active_sources: number;
}

export interface TrendPoint {
  date: string;
  count: number;
}

export interface AccessLog {
  id: number;
  username: string;
  source: string;
  action: string;
  records: number;
  ip: string;
  time: string;
}

@Injectable({ providedIn: 'root' })
export class LeakDetectionService {
  private api = environment.apiUrl;

  constructor(private http: HttpClient) {}

  getAlerts(): Observable<Alert[]> {
    return this.http.get<Alert[]>(`${this.api}/alerts`);
  }

  resolveAlert(id: number): Observable<any> {
    return this.http.put(`${this.api}/alerts/${id}/resolve`, {});
  }

  getStats(): Observable<Stats> {
    return this.http.get<Stats>(`${this.api}/stats`);
  }

  getTrend(): Observable<TrendPoint[]> {
    return this.http.get<TrendPoint[]>(`${this.api}/alerts/trend`);
  }

  getLogs(): Observable<AccessLog[]> {
    return this.http.get<AccessLog[]>(`${this.api}/logs`);
  }

  triggerDetection(): Observable<any> {
    return this.http.post(`${this.api}/detect`, {});
  }
}
