import { Component, OnInit } from '@angular/core';
import { ExpenseService } from '../../services/expense.service';

@Component({
  selector: 'app-employee-dashboard',
  templateUrl: './employee-dashboard.component.html',
})
export class EmployeeDashboardComponent implements OnInit {
  expenses: any[] = [];
  currentExpense: any = { description: '', amount: null };
  editMode = false;
  showForm = false;
  error: string | null = null;

  constructor(private expenseService: ExpenseService) {}

  ngOnInit() {
    this.loadExpenses();
  }

  loadExpenses() {
    this.expenseService.getExpenses().subscribe({
      next: (res: any) => {
        this.expenses = res;
        this.error = null;
      },
      error: (err: any) => {
        this.error = 'Failed to load expenses';
        console.error(err);
      },
    });
  }

  addNew() {
    this.editMode = false;
    this.currentExpense = { description: '', amount: null };
    this.showForm = true;
  }

  edit(expense: any) {
    this.editMode = true;
    this.currentExpense = { ...expense };
    this.showForm = true;
  }

  delete(id: number) {
    this.expenseService.deleteExpense(id).subscribe({
      next: () => this.loadExpenses(),
      error: (err) => {
        this.error = 'Failed to delete expense';
        console.error(err);
      },
    });
  }

  saveExpense() {
    if (this.editMode) {
      this.expenseService.updateExpense(this.currentExpense.id, this.currentExpense).subscribe({
        next: () => {
          this.editMode = false;
          this.showForm = false;
          this.currentExpense = { description: '', amount: null };
          this.loadExpenses();
        },
        error: (err) => {
          this.error = 'Failed to update expense';
          console.error(err);
        },
      });
    } else {
      this.expenseService.addExpense(this.currentExpense).subscribe({
        next: () => {
          this.showForm = false;
          this.currentExpense = { description: '', amount: null };
          this.loadExpenses();
        },
        error: (err) => {
          this.error = 'Failed to add expense';
          console.error(err);
        },
      });
    }
  }
}
