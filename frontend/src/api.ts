export interface ScrapeResponse {
  message: string;
  chunks: number;
  title: string;
}

export interface ChatResponse {
  answer: string;
}

export async function scrapeUrl(url: string): Promise<ScrapeResponse> {
  const res = await fetch("/api/scrape", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? "Scrape failed");
  }

  return res.json();
}

export async function askQuestion(question: string): Promise<ChatResponse> {
  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? "Chat request failed");
  }

  return res.json();
}
