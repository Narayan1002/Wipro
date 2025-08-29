import { Component } from '@angular/core';
import { AuthService } from '../../services/auth.service';
import { Router } from '@angular/router';

@Component({
  selector: 'app-register',
  templateUrl: './register.component.html',
})
export class RegisterComponent {
  user = { name: '', email: '', password: '', role: '' };
  error: string | null = null;

  constructor(private auth: AuthService, private router: Router) {}

  register() {
    this.auth.register(this.user).subscribe({
      next: () => {
        this.error = null;
        this.router.navigate(['/login']);
      },
      error: (err: any) => {
        this.error = err.error?.error || 'Registration failed';
      },
    });
  }
}
