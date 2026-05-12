import type { BoardData } from "./kanban";

const BASE = process.env.NEXT_PUBLIC_API_URL ?? "";

function authHeaders(): HeadersInit {
  const token = localStorage.getItem("token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export async function login(username: string, password: string): Promise<string> {
  const res = await fetch(`${BASE}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  if (!res.ok) throw new Error("Invalid credentials");
  const data = await res.json();
  return data.token as string;
}

export async function fetchBoard(): Promise<BoardData> {
  const res = await fetch(`${BASE}/kanban/board`, { headers: authHeaders() });
  if (res.status === 401) throw new Error("Unauthorized");
  if (!res.ok) throw new Error("Failed to load board");
  return res.json();
}

export async function saveBoard(board: BoardData): Promise<void> {
  const res = await fetch(`${BASE}/kanban/board`, {
    method: "PUT",
    headers: { "Content-Type": "application/json", ...authHeaders() },
    body: JSON.stringify(board),
  });
  if (!res.ok) throw new Error("Failed to save board");
}
