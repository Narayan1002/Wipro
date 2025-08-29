import { Component, OnInit } from '@angular/core';
import { ManagerService } from '../../services/manager.service';

@Component({
  selector: 'app-manager-dashboard',
  templateUrl: './manager-dashboard.component.html',
})
export class ManagerDashboardComponent implements OnInit {
  expenses: any[] = [];
  error: string | null = null;

  remarksMap: { [key: number]: string } = {};

  constructor(private managerService: ManagerService) {}

  ngOnInit() {
    this.loadExpenses();
  }

  loadExpenses() {
    this.managerService.getTeamExpenses().subscribe({
      next: (res: any) => {
        this.expenses = res;
        this.error = null;

        this.expenses.forEach(e => {
          if (!this.remarksMap[e.id]) {
            this.remarksMap[e.id] = e.remarks || '';
          }
        });
      },
      error: (err) => {
        this.error = 'Failed to load team expenses';
        console.error(err);
      },
    });
  }

  approve(id: number) {
    this.managerService.updateStatus(id, { status: 'Approved', remarks: this.remarksMap[id] || 'Approved by Manager' }).subscribe({
      next: () => this.loadExpenses(),
      error: (err) => {
        this.error = 'Failed to approve expense';
        console.error(err);
      },
    });
  }

  reject(id: number) {
    this.managerService.updateStatus(id, { status: 'Rejected', remarks: this.remarksMap[id] || 'Rejected by Manager' }).subscribe({
      next: () => this.loadExpenses(),
      error: (err) => {
        this.error = 'Failed to reject expense';
        console.error(err);
      },
    });
  }
}
