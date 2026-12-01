import { useState } from "react";
import StarRating from "./StarRating.jsx";

export default function MovieForm({ onAdd }) {
  const [title, setTitle] = useState("");
  const [rating, setRating] = useState(0);
  const [review, setReview] = useState("");

  function handleSubmit(e) {
    e.preventDefault();
    if (title.trim() === "") return;
    onAdd(title.trim(), rating, review.trim());
    // reset the form
    setTitle("");
    setRating(0);
    setReview("");
  }

  return (
    <form className="movie-form" onSubmit={handleSubmit}>
      <input
        type="text"
        placeholder="Movie title"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
      />
      <div className="form-row">
        <span className="label">Your rating:</span>
        <StarRating value={rating} onChange={setRating} />
      </div>
      <textarea
        placeholder="Write a short review (optional)"
        value={review}
        onChange={(e) => setReview(e.target.value)}
        rows={2}
      />
      <button type="submit" className="primary-btn" disabled={title.trim() === ""}>
        Add movie
      </button>
    </form>
  );
}
