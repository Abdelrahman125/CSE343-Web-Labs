import { useState } from "react";
import StarRating from "./StarRating.jsx";

export default function MovieCard({ movie, onRemove, onRate, onReview }) {
  const [isEditing, setIsEditing] = useState(false);
  const [draft, setDraft] = useState(movie.review);

  function saveReview() {
    onReview(draft.trim());
    setIsEditing(false);
  }

  function startEditing() {
    setDraft(movie.review);
    setIsEditing(true);
  }

  return (
    <li className="movie-card">
      <div className="movie-header">
        <h3>{movie.title}</h3>
        <button className="remove-btn" onClick={onRemove} title="Remove movie">
          ✕
        </button>
      </div>

      {/* Requirement 4: show the given stars as emojis */}
      <div className="emoji-stars">
        {movie.rating > 0 ? "⭐".repeat(movie.rating) : "Not rated yet"}
        <span className="rating-text">
          {movie.rating > 0 && ` ${movie.rating}/5`}
        </span>
      </div>

      {/* Requirement 3: change the star rating */}
      <StarRating value={movie.rating} onChange={onRate} />

      {/* Requirement 2: comment review */}
      {isEditing ? (
        <div className="review-edit">
          <textarea
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            rows={2}
            placeholder="What did you think?"
            autoFocus
          />
          <div className="review-actions">
            <button className="primary-btn small" onClick={saveReview}>
              Save
            </button>
            <button className="ghost-btn small" onClick={() => setIsEditing(false)}>
              Cancel
            </button>
          </div>
        </div>
      ) : (
        <div className="review">
          {movie.review ? (
            <p>💬 {movie.review}</p>
          ) : (
            <p className="muted">No review yet.</p>
          )}
          <button className="link-btn" onClick={startEditing}>
            {movie.review ? "Edit review" : "Add review"}
          </button>
        </div>
      )}
    </li>
  );
}
