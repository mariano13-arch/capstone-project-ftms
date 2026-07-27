import type { NavigationIconName } from "./navigation";
import { NavigationIcon } from "./navigation";

interface PagePlaceholderProps {
  title: string;
  description: string;
  icon: NavigationIconName;
}

export function PagePlaceholder({
  title,
  description,
  icon,
}: PagePlaceholderProps) {
  return (
    <section className="page-placeholder" aria-labelledby="page-title">
      <div className="page-placeholder__icon" aria-hidden="true">
        <NavigationIcon name={icon} />
      </div>
      <p className="page-placeholder__eyebrow">FTMS Module</p>
      <h1 id="page-title">{title}</h1>
      <p className="page-placeholder__description">{description}</p>
      <div className="page-placeholder__status">
        <span aria-hidden="true" />
        Module foundation ready
      </div>
      <p className="page-placeholder__future">
        Functional workflows will be added in a future feature branch.
      </p>
    </section>
  );
}
