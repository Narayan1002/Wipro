import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { AuthService } from './auth.service';
import { Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class ExpenseService {
  private api = 'http://localhost:9090/expense/expenses';

  constructor(private http: HttpClient, private auth: AuthService) {}

  private getHeaders() {
    return { headers: new HttpHeaders({ Authorization: `Bearer ${this.auth.getToken()}` }) };
  }

  getExpenses(): Observable<any> {
    return this.http.get(this.api, this.getHeaders());
  }

  addExpense(data: any): Observable<any> {
    return this.http.post(this.api, data, this.getHeaders());
  }

  updateExpense(id: number, data: any): Observable<any> {
    return this.http.put(`${this.api}/${id}`, data, this.getHeaders());
  }

  deleteExpense(id: number): Observable<any> {
    return this.http.delete(`${this.api}/${id}`, this.getHeaders());
  }
}
