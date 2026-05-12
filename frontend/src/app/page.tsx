"use client";

import { useEffect, useState } from "react";
import { KanbanBoard } from "@/components/KanbanBoard";
import { LoginPage } from "@/components/LoginPage";

export default function Home() {
  const [authed, setAuthed] = useState<boolean | null>(null);

  useEffect(() => {
    setAuthed(!!localStorage.getItem("token"));
  }, []);

  // Avoid flash of wrong page on first render
  if (authed === null) return null;

  if (!authed) {
    return <LoginPage onLogin={() => setAuthed(true)} />;
  }

  return <KanbanBoard onLogout={() => setAuthed(false)} />;
}
