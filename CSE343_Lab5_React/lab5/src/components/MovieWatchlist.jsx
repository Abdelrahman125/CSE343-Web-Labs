import { useState } from "react";
import MovieForm from "./MovieForm.jsx";
import MovieCard from "./MovieCard.jsx";

const initialMovies = [
  { id: 1, title: "Inception", rating: 5, review: "Mind-bending, loved the ending." },
  { id: 2, title: "The Martian", rating: 4, review: "" },
];

export default function MovieWatchlist() {
  const [movies, setMovies] = useState(initialMovies);
  const [nextId, setNextId] = useState(3);

  function addMovie(title, rating, review) {
    setMovies([...movies, { id: nextId, title, rating, review }]);
    setNextId(nextId + 1);
  }

  function removeMovie(id) {
    setMovies(movies.filter((m) => m.id !== id));
  }

  // update one field (rating or review) of one movie
  function updateMovie(id, changes) {
    setMovies(movies.map((m) => (m.id === id ? { ...m, ...changes } : m)));
  }

  const totalStars = movies.reduce((sum, m) => sum + m.rating, 0);

  return (
    <section className="card">
      <h1>🎬 Movies Watchlist</h1>
      <p className="subtitle">
        {movies.length} movie{movies.length !== 1 && "s"} · {totalStars} ⭐ given in total
      </p>

      <MovieForm onAdd={addMovie} />

      {movies.length === 0 ? (
        <p className="empty">No movies yet — add the first one you watched!</p>
      ) : (
        <ul className="movie-list">
          {movies.map((movie) => (
            <MovieCard
              key={movie.id}
              movie={movie}
              onRemove={() => removeMovie(movie.id)}
              onRate={(rating) => updateMovie(movie.id, { rating })}
              onReview={(review) => updateMovie(movie.id, { review })}
            />
          ))}
        </ul>
      )}
    </section>
  );
}
