import { useAuth } from "../auth/useAuth";

export function DashboardPage() {
  const { user } = useAuth();

  if (!user) {
    return null;
  }

  return (
    <section className="dashboard-welcome" aria-labelledby="dashboard-title">
      <p className="dashboard-welcome__eyebrow">Operations Overview</p>
      <h1 id="dashboard-title">Welcome back, {user.display_name}</h1>
      <p className="dashboard-welcome__intro">
        The FTMS dashboard shell is ready for future fleet visibility, dispatch
        coordination, and validated operational insights.
      </p>

      <div className="dashboard-foundation">
        <article className="dashboard-foundation__card dashboard-foundation__card--accent">
          <p className="dashboard-foundation__label">Foundation Status</p>
          <h2>Dashboard shell ready</h2>
          <p>
            Navigation, authenticated account controls, and reusable content
            routing are now in place.
          </p>
        </article>
        <article className="dashboard-foundation__card">
          <p className="dashboard-foundation__label">Future Scope</p>
          <h2>Operational modules</h2>
          <p>
            Live data and workflow features will be introduced only in their
            approved feature branches.
          </p>
        </article>
      </div>
    </section>
  );
}
