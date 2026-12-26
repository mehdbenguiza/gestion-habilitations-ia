/// <reference types="vite/client" />

// Docker uses the same-origin Nginx proxy. Vite dev runs beside FastAPI.
const configured = import.meta.env.VITE_API_URL?.trim();
export const API_BASE = (configured || (import.meta.env.DEV ? 'http://127.0.0.1:8000' : '/api'))
  .replace(/\/+$/, '');
