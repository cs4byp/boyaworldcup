// Resilient API base URL resolver.
// - If REACT_APP_BACKEND_URL is a valid absolute URL (starts with http:// or https://), use it
// - Otherwise fall back to same-origin (window.location.origin), so production deployments
//   serving the frontend and backend on the same domain always work,
//   even if the env variable was misconfigured (e.g., missing protocol, has trailing path, etc.)

const envUrl = (process.env.REACT_APP_BACKEND_URL || '').trim().replace(/\/+$/, '');

function resolveBackendUrl() {
  if (/^https?:\/\//i.test(envUrl)) {
    return envUrl;
  }
  if (typeof window !== 'undefined' && window.location && window.location.origin) {
    return window.location.origin;
  }
  return '';
}

export const BACKEND_URL = resolveBackendUrl();
export const API = `${BACKEND_URL}/api`;
