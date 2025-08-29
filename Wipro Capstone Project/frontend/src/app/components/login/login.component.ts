import { Component } from '@angular/core';
import { AuthService } from '../../services/auth.service';
import { Router } from '@angular/router';

@Component({
  selector: 'app-login',
  templateUrl: './login.component.html',
})
export class LoginComponent {
  user = { email: '', password: '' };
  error: string | null = null;

  constructor(private auth: AuthService, private router: Router) {}

  login() {
    this.auth.login(this.user.email, this.user.password).subscribe({
      next: (res: any) => {
        this.error = null;
        if (res.token) {
          this.auth.saveToken(res.token);
          // Decode token payload to get user role
          const payload = JSON.parse(atob(res.token.split('.')[1]));
          if (payload.role === 'MANAGER') {
            this.router.navigate(['/manager']);
          } else {
            this.router.navigate(['/employee']);
          }
        }
      },
      error: (err: any) => {
        this.error = err.error?.error || 'Login failed';
      },
    });
  }
}
