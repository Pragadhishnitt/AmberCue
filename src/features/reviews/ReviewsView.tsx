import { useQueries, useQuery } from "@tanstack/react-query";
import { getAmberApi } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import type { Issue } from "@/api/types";
import { useProjectContext } from "@/components/app/ProjectContext";
import {
  EmptyState,
  ErrorBanner,
  LoadingSkeleton,
} from "@/components/ui/state-panels";
import { ReviewCard } from "./ReviewCard";

export function ReviewsView() {
  const { workspaceId, project, suppliers } = useProjectContext();

  const reviewsQuery = useQuery({
    queryKey: queryKeys.reviews(workspaceId, project.id),
    queryFn: () => getAmberApi().listReviews({ project_id: project.id }),
  });

  const reviews = reviewsQuery.data ?? [];
  const findingIds = Array.from(new Set(reviews.map((r) => r.finding_id)));

  const issueQueries = useQueries({
    queries: findingIds.map((findingId) => ({
      queryKey: queryKeys.issue(workspaceId, project.id, findingId),
      queryFn: () =>
        getAmberApi().getIssue({ project_id: project.id, issue_id: findingId }),
      enabled: Boolean(project.id),
    })),
  });

  const issueMap = new Map<string, Issue>();
  for (const q of issueQueries) {
    if (q.data) {
      issueMap.set(q.data.finding.id, q.data);
    }
  }

  if (reviewsQuery.isLoading) {
    return <LoadingSkeleton rows={3} />;
  }

  if (reviewsQuery.isError) {
    return (
      <ErrorBanner
        error={reviewsQuery.error}
        onRetry={() => void reviewsQuery.refetch()}
      />
    );
  }

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-base font-semibold text-ivory">Reviews</h2>
        <p className="text-sm text-ivory/70">
          Approve, revise, correct, or pause follow-ups with cited evidence.
        </p>
      </div>

      {reviews.length === 0 ? (
        <EmptyState title="No open or resolved reviews for this project." />
      ) : (
        <div className="space-y-4">
          {reviews.map((review) => (
            <ReviewCard
              key={review.id}
              workspaceId={workspaceId}
              projectId={project.id}
              review={review}
              issue={issueMap.get(review.finding_id)}
              suppliers={suppliers}
            />
          ))}
        </div>
      )}
    </div>
  );
}
