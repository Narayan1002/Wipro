import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { AuthService } from './auth.service';
import { Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class ManagerService {
  private api = 'http://localhost:9090/manager/expenses';

  constructor(private http: HttpClient, private auth: AuthService) {}

  private getHeaders() {
    return { headers: new HttpHeaders({ Authorization: `Bearer ${this.auth.getToken()}` }) };
  }

  getTeamExpenses(): Observable<any> {
    return this.http.get(this.api, this.getHeaders());
  }

  updateStatus(id: number, data: any): Observable<any> {
    return this.http.put(`${this.api}/${id}/status`, data, this.getHeaders());
  }
}
