export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

const API_BASE = API_BASE_URL;

const TOKEN_STORAGE_KEY = "hireflow_access_token";

export class ApiError extends Error {
  status: number;
  code: string;

  constructor(status: number, message: string, code = "API_ERROR") {
    super(message);
    this.status = status;
    this.code = code;
  }
}

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setStoredToken(token: string): void {
  if (typeof window === "undefined") return;
  window.localStorage.setItem(TOKEN_STORAGE_KEY, token);
}

export function clearStoredToken(): void {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem(TOKEN_STORAGE_KEY);
}

interface RequestOptions {
  method?: "GET" | "POST" | "PATCH" | "PUT" | "DELETE";
  body?: unknown;
  auth?: boolean;
}

export async function apiRequest<T>(
  path: string,
  options: RequestOptions = {}
): Promise<T> {
  const { method = "GET", body, auth = true } = options;
  const headers: Record<string, string> = {
    Accept: "application/json",
  };
  if (body !== undefined) {
    headers["Content-Type"] = "application/json";
  }
  if (auth) {
    const token = getStoredToken();
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }
  }

  let response: Response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
      cache: "no-store",
    });
  } catch {
    throw new ApiError(
      0,
      "Unable to reach the SmartHire API server. Ensure the backend is running on localhost:8000.",
      "NETWORK_ERROR"
    );
  }

  if (response.status === 204) {
    return undefined as T;
  }

  const data = (await response.json().catch(() => ({}))) as Record<string, unknown>;
  if (!response.ok) {
    const message =
      typeof data.detail === "string"
        ? data.detail
        : "Request failed. Please verify your inputs and try again.";
    const code = typeof data.code === "string" ? data.code : "HTTP_ERROR";
    throw new ApiError(response.status, message, code);
  }
  return data as T;
}

export async function apiFormRequest<T>(
  path: string,
  formData: FormData,
  options: { auth?: boolean } = {}
): Promise<T> {
  const { auth = true } = options;
  const headers: Record<string, string> = {
    Accept: "application/json",
  };
  if (auth) {
    const token = getStoredToken();
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }
  }

  let response: Response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      method: "POST",
      headers,
      body: formData,
      cache: "no-store",
    });
  } catch {
    throw new ApiError(
      0,
      "Unable to reach the SmartHire API server. Ensure the backend is running on localhost:8000.",
      "NETWORK_ERROR"
    );
  }

  const data = (await response.json().catch(() => ({}))) as Record<string, unknown>;
  if (!response.ok) {
    const message =
      typeof data.detail === "string"
        ? data.detail
        : "Upload failed. Please verify the file format (PDF/DOCX) and size limit.";
    const code = typeof data.code === "string" ? data.code : "HTTP_ERROR";
    throw new ApiError(response.status, message, code);
  }
  return data as T;
}
