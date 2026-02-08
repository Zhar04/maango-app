import { lazy, Suspense } from "react";
import { NotificationProvider } from "./context/NotificationContext";
import { AppProvider, useApp } from "./context/AppContext";
import TopNav from "./components/layout/TopNav";
import ConnectionStatus from "./components/layout/ConnectionStatus";
import LoadingSpinner from "./components/ui/LoadingSpinner";

// ── Lazy-loaded page components (code splitting) ─────
const Dashboard = lazy(() => import("./components/dashboard/Dashboard"));
const LessonsList = lazy(() => import("./components/lessons/LessonsList"));
// Future: const AssessmentPage = lazy(() => import("./pages/AssessmentPage"));
// Future: const HistoryPage = lazy(() => import("./pages/HistoryPage"));
// Future: const ResultsPage = lazy(() => import("./pages/ResultsPage"));

function AppContent() {
  const { currentView, isLoading } = useApp();

  if (isLoading) return <LoadingSpinner text="Connecting to database…" />;

  const renderView = () => {
    switch (currentView) {
      case "dashboard":
        return <Dashboard />;
      case "lessons":
        return <LessonsList />;
      case "history":
        return (
          <div className="max-w-5xl mx-auto text-center py-20 text-slate-400">
            <div className="text-5xl mb-4">📊</div>
            <p>History view — component ready for implementation</p>
          </div>
        );
      case "test":
        return (
          <div className="max-w-5xl mx-auto text-center py-20 text-slate-400">
            <div className="text-5xl mb-4">📝</div>
            <p>Assessment engine — component ready for implementation</p>
          </div>
        );
      default:
        return <Dashboard />;
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-orange-50 to-blue-50">
      <TopNav />
      <main className="p-6 md:p-10">
        <Suspense fallback={<LoadingSpinner />}>{renderView()}</Suspense>
      </main>
      <ConnectionStatus />
    </div>
  );
}

export default function App() {
  return (
    <NotificationProvider>
      <AppProvider>
        <AppContent />
      </AppProvider>
    </NotificationProvider>
  );
}
