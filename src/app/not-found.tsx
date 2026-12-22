import Link from "next/link";

export default function NotFound() {
  return (
    <main className="wrap lost">
      <h1>This page got cut in the edit.</h1>
      <p className="lead">The address is wrong, or the video was removed.</p>
      <Link className="btn btn-ink" href="/#work">See all the videos</Link>
    </main>
  );
}
