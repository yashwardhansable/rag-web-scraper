import { useState } from "react";
import { scrapeUrl } from "../api";

export default function ScrapePanel() {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState<{ ok: boolean; text: string } | null>(
    null
  );

  async function handleScrape() {
    const trimmed = url.trim();
    if (!trimmed) return;

    setLoading(true);
    setStatus(null);

    try {
      const res = await scrapeUrl(trimmed);
      setStatus({
        ok: true,
        text: `Scraped "${res.title}" — ${res.chunks} chunks stored.`,
      });
      setUrl("");
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Scrape failed";
      setStatus({ ok: false, text: msg });
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="scrape-panel">
      <h2>Scrape a URL</h2>
      <form
        className="scrape-form"
        onSubmit={(e) => {
          e.preventDefault();
          handleScrape();
        }}
      >
        <input
          type="text"
          placeholder="https://example.com/page"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          disabled={loading}
        />
        <button type="submit" disabled={loading || !url.trim()}>
          {loading ? "Scraping..." : "Scrape"}
        </button>
      </form>
      {status && (
        <p className={status.ok ? "status-ok" : "status-err"}>{status.text}</p>
      )}
    </section>
  );
}
