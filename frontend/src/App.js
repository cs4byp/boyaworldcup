import "@/App.css";
import "@/index.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { AuthProvider } from "./contexts/AuthContext";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { Toaster } from "./components/ui/sonner";
import { Home } from "./pages/Home";
import { Results } from "./pages/Results";
import { Standings } from "./pages/Standings";
import { Knockout } from "./pages/Knockout";
import { Login } from "./pages/Login";
import { AdminLayout } from "./components/AdminLayout";
import { AdminDashboard } from "./pages/admin/AdminDashboard";
import { AdminMatches } from "./pages/admin/AdminMatches";
import { AdminStandings } from "./pages/admin/AdminStandings";
import { AdminKnockout } from "./pages/admin/AdminKnockout";

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/results" element={<Results />} />
          <Route path="/standings" element={<Standings />} />
          <Route path="/knockout" element={<Knockout />} />
          <Route path="/login" element={<Login />} />
          <Route
            path="/admin"
            element={
              <ProtectedRoute>
                <AdminLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<AdminDashboard />} />
            <Route path="matches" element={<AdminMatches />} />
            <Route path="standings" element={<AdminStandings />} />
            <Route path="knockout" element={<AdminKnockout />} />
          </Route>
        </Routes>
        <Toaster />
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;