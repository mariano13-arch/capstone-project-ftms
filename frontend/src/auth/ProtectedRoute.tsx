import { Navigate, Outlet, useLocation } from "react-router-dom";

import { BrandedLoadingScreen } from "../components/brand/BrandedLoadingScreen";
import { useAuth } from "./useAuth";

export function ProtectedRoute() {
  const { status } = useAuth();
  const location = useLocation();

  if (status === "checking") {
    return <BrandedLoadingScreen />;
  }
  if (status !== "authenticated") {
    return (
      <Navigate
        to="/login"
        replace
        state={{ from: location.pathname }}
      />
    );
  }
  return <Outlet />;
}
