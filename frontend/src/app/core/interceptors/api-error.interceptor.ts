import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { catchError, throwError } from 'rxjs';

export const apiErrorInterceptor: HttpInterceptorFn = (request, next) => {
  return next(request).pipe(
    catchError((error: HttpErrorResponse) => {
      const message = error.error?.message || error.message || 'Erro inesperado na comunicacao com a API.';
      return throwError(() => new Error(message));
    })
  );
};
