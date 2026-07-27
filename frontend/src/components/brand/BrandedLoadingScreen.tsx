import { BrandMark } from "./BrandMark";

export function BrandedLoadingScreen() {
  return (
    <main
      className="brand-loading"
      role="status"
      aria-live="polite"
      aria-label="Initializing Fleet Operations"
    >
      <div className="brand-loading__content">
        <BrandMark />
        <p>Initializing Fleet Operations</p>
        <span className="brand-loading__dots" aria-hidden="true">
          <i />
          <i />
          <i />
        </span>
      </div>
    </main>
  );
}
