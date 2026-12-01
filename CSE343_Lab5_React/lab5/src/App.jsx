import { useState } from "react";
import MovieWatchlist from "./components/MovieWatchlist.jsx";
import CommentsSection from "./components/CommentsSection.jsx";

export default function App() {
  const [tab, setTab] = useState("movies");

  return (
    <div className="page">
      <nav className="tabs">
        <button
          className={tab === "movies" ? "tab active" : "tab"}
          onClick={() => setTab("movies")}
        >
          Task 1 · Movie Watchlist
        </button>
        <button
          className={tab === "comments" ? "tab active" : "tab"}
          onClick={() => setTab("comments")}
        >
          Task 2 · Comments
        </button>
      </nav>

      {tab === "movies" ? <MovieWatchlist /> : <CommentsSection />}
    </div>
  );
}
