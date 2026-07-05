import axios from "axios";
import type {
  Account,
  AuthUser,
  Budget,
  FlaggedTransaction,
  Goal,
  Transaction,
} from "./types";

const DJANGO_URL =
  process.env.NEXT_PUBLIC_DJANGO_API_URL ?? "http://127.0.0.1:8000/api";
const FASTAPI_URL =
  process.env.NEXT_PUBLIC_FASTAPI_URL ?? "http://127.0.0.1:8001";

export const TOKEN_STORAGE_KEY = "finsight_token";

export const djangoApi = axios.create({ baseURL: DJANGO_URL });
export const fastapiApi = axios.create({ baseURL: FASTAPI_URL });

// Automatically attach `Authorization: Token <token>` to every Django request,
// reading the token that AuthContext persists to localStorage.
djangoApi.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = window.localStorage.getItem(TOKEN_STORAGE_KEY);
    if (token) {
      config.headers.set("Authorization", `Token ${token}`);
    }
  }
  return config;
});

// ---------------------------------------------------------------------------
// Django REST API
// ---------------------------------------------------------------------------
export async function login(
  username: string,
  password: string,
): Promise<string> {
  const res = await djangoApi.post<{ token: string }>("/auth/login/", {
    username,
    password,
  });
  return res.data.token;
}

export async function getCurrentUser(): Promise<AuthUser> {
  const res = await djangoApi.get<AuthUser>("/auth/me/");
  return res.data;
}

export async function getAccounts(): Promise<Account[]> {
  const res = await djangoApi.get<Account[]>("/accounts/");
  return res.data;
}

export async function getTransactions(): Promise<Transaction[]> {
  const res = await djangoApi.get<Transaction[]>("/transactions/");
  return res.data;
}

export async function getBudgets(): Promise<Budget[]> {
  const res = await djangoApi.get<Budget[]>("/budgets/");
  return res.data;
}

export async function getGoals(): Promise<Goal[]> {
  const res = await djangoApi.get<Goal[]>("/goals/");
  return res.data;
}

// ---------------------------------------------------------------------------
// FastAPI AI service
// ---------------------------------------------------------------------------
export async function sendChatMessage(
  userId: number,
  sessionId: string,
  message: string,
): Promise<string> {
  const res = await fastapiApi.post<{ reply?: string; response?: string }>(
    "/chat/message",
    { user_id: userId, session_id: sessionId, message },
  );
  // The service returns { session_id, reply }; fall back to `response` for
  // compatibility.
  return res.data.reply ?? res.data.response ?? "";
}

export async function scanAnomalies(
  userId: number,
): Promise<FlaggedTransaction[]> {
  const res = await fastapiApi.post<{ flagged?: FlaggedTransaction[] }>(
    `/anomaly/scan/${userId}`,
  );
  return res.data.flagged ?? [];
}
