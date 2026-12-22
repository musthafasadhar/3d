"use client";

export default function ErrorPage({ reset }: { reset: () => void }) {
  return (
    <main className="wrap lost">
      <h1>The page stopped loading.</h1>
      <p className="lead">Your connection may have dropped. Load it again, or message me on WhatsApp.</p>
      <div className="actions"><button className="btn btn-ink" onClick={reset}>Load again</button><a className="btn btn-line" href="https://wa.me/918977855998">WhatsApp</a></div>
    </main>
  );
}
