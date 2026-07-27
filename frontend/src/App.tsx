import { Navigate, Route, Routes } from "react-router-dom";

import { ProtectedRoute } from "./auth/ProtectedRoute";
import { useAuth } from "./auth/useAuth";
import { BrandedLoadingScreen } from "./components/brand/BrandedLoadingScreen";
import { LoginPage } from "./pages/LoginPage";
import { ProtectedPage } from "./pages/ProtectedPage";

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
        <Route path="/" element={<ProtectedPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
