import { createBrowserRouter, Link } from "react-router-dom";
import { ProjectLayout } from "@/components/app/ProjectLayout";
import { BackgroundVideo } from "@/components/landing/BackgroundVideo";
import { LandingPage } from "@/components/landing/LandingPage";
import { ProtectedRoute } from "@/features/auth/ProtectedRoute";
import { RegisterPage } from "@/features/auth/RegisterPage";
import { SignInPage } from "@/features/auth/SignInPage";
import { ImportFlowView } from "@/features/imports/ImportFlowView";
import { IntegrationsView } from "@/features/integrations/IntegrationsView";
import { DeliveriesView } from "@/features/overview/DeliveriesView";
import { EquipmentDetailView } from "@/features/overview/EquipmentDetailView";
import { IssueDetailView } from "@/features/overview/IssueDetailView";
import { OrdersView } from "@/features/overview/OrdersView";
import { OverviewView } from "@/features/overview/OverviewView";
import { SuppliersView } from "@/features/overview/SuppliersView";
import { ProjectsPage } from "@/features/projects/ProjectsPage";
import { ReviewsView } from "@/features/reviews/ReviewsView";
import { SettingsView } from "@/features/settings/SettingsView";

function NotFoundPage() {
  return (
    <div className="relative min-h-screen flex items-center justify-center overflow-hidden bg-[#0e0c10] p-6 text-charcoal">
      <BackgroundVideo />
      <div className="relative z-10 rounded-card border border-border bg-surface p-6 max-w-md space-y-3 text-center shadow-[0_24px_60px_-15px_rgba(0,0,0,0.65)]">
        <h1 className="text-lg font-semibold">Page not found</h1>
        <p className="text-sm text-muted">
          The requested page does not exist in Amber Cue.
        </p>
        <Link
          to="/"
          className="inline-flex items-center justify-center rounded-control bg-amber px-4 py-2 text-sm font-medium text-white hover:bg-amber-hover"
        >
          Return home
        </Link>
      </div>
    </div>
  );
}

export function createAppRouter() {
  return createBrowserRouter([
    {
      path: "/",
      element: <LandingPage />,
    },
    {
      path: "/sign-in",
      element: <SignInPage />,
    },
    {
      path: "/register",
      element: <RegisterPage />,
    },
    {
      element: <ProtectedRoute />,
      children: [
        {
          path: "/projects",
          element: <ProjectsPage />,
        },
        {
          path: "/projects/:projectId",
          element: <ProjectLayout />,
          children: [
            {
              index: true,
              element: <OverviewView />,
            },
            {
              path: "orders",
              element: <OrdersView />,
            },
            {
              path: "suppliers",
              element: <SuppliersView />,
            },
            {
              path: "deliveries",
              element: <DeliveriesView />,
            },
            {
              path: "equipment/:equipmentId",
              element: <EquipmentDetailView />,
            },
            {
              path: "issues/:issueId",
              element: <IssueDetailView />,
            },
            {
              path: "reviews",
              element: <ReviewsView />,
            },
            {
              path: "import",
              element: <ImportFlowView />,
            },
            {
              path: "import/:importId",
              element: <ImportFlowView />,
            },
            {
              path: "settings",
              element: <SettingsView />,
            },
            {
              path: "integrations",
              element: <IntegrationsView />,
            },
          ],
        },
      ],
    },
    {
      path: "*",
      element: <NotFoundPage />,
    },
  ]);
}
