import { Navigate, Route, Routes } from "react-router-dom";

import { ProtectedRoute } from "./auth/ProtectedRoute";
import { useAuth } from "./auth/useAuth";
import { BrandedLoadingScreen } from "./components/brand/BrandedLoadingScreen";
import { AppLayout } from "./components/layout/AppLayout";
import { DashboardPage } from "./pages/DashboardPage";
import { DispatchingPage } from "./pages/DispatchingPage";
import { DriversPage } from "./pages/DriversPage";
import { FuelAnalyticsPage } from "./pages/FuelAnalyticsPage";
import { LoginPage } from "./pages/LoginPage";
import { MaintenancePage } from "./pages/MaintenancePage";
import { ReportsPage } from "./pages/ReportsPage";
import { SettingsPage } from "./pages/SettingsPage";
import { TrackingPage } from "./pages/TrackingPage";
import { VehiclesPage } from "./pages/VehiclesPage";

function LoginRoute() {
  const { status } = useAuth();

  if (status === "checking") {
    return <BrandedLoadingScreen />;
  }
  if (status === "authenticated") {
    return <Navigate to="/" replace />;
  }
  return <LoginPage />;
}

export function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginRoute />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route index element={<DashboardPage />} />
          <Route path="vehicles" element={<VehiclesPage />} />
          <Route path="tracking" element={<TrackingPage />} />
          <Route path="dispatching" element={<DispatchingPage />} />
          <Route path="drivers" element={<DriversPage />} />
          <Route path="fuel-analytics" element={<FuelAnalyticsPage />} />
          <Route path="maintenance" element={<MaintenancePage />} />
          <Route path="reports" element={<ReportsPage />} />
          <Route path="settings" element={<SettingsPage />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
