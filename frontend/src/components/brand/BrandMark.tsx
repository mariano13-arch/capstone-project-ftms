import "./brand.css";

interface BrandMarkProps {
  tone?: "dark" | "light";
  compact?: boolean;
}

export function BrandMark({
  tone = "dark",
  compact = false,
}: BrandMarkProps) {
  const classes = [
    "brand-mark",
    `brand-mark--${tone}`,
    compact ? "brand-mark--compact" : "",
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <div
      className={classes}
      role="img"
      aria-label="Oxford Suites Makati"
    >
      <span className="brand-mark__monogram" aria-hidden="true">
        O
      </span>
      <span className="brand-mark__wordmark" aria-hidden="true">
        <strong>Oxford Suites</strong>
        <small>Makati</small>
      </span>
    </div>
  );
}
