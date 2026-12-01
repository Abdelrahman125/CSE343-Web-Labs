// Reusable star picker. Parent owns the value; we just report clicks back.
export default function StarRating({ value, onChange, max = 5 }) {
  const stars = [];
  for (let i = 1; i <= max; i++) {
    stars.push(
      <button
        key={i}
        type="button"
        className={i <= value ? "star filled" : "star"}
        onClick={() => onChange(i === value ? 0 : i)} // click same star again to clear
        title={`${i} star${i > 1 ? "s" : ""}`}
      >
        ★
      </button>
    );
  }
  return <div className="star-rating">{stars}</div>;
}
