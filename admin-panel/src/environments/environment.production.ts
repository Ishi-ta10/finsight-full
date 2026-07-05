// Production build config (used via angular.json fileReplacements).
// Replace the placeholder URLs with your deployed Django + FastAPI URLs
// BEFORE running `ng build`.
export const environment = {
  production: true,
  djangoApiUrl: 'https://YOUR-DJANGO-SERVICE.onrender.com/api',
  fastapiUrl: 'https://YOUR-FASTAPI-SERVICE.onrender.com',
};
