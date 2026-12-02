import { zodResolver } from "@hookform/resolvers/zod";
import { FolderPlus } from "lucide-react";
import { useRef, useState } from "react";
import { Controller, useForm } from "react-hook-form";
import { z } from "zod";
import { getAmberApi } from "@/api/client";
import { AmberError } from "@/api/errors";
import type { Project } from "@/api/types";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { ErrorBanner } from "@/components/ui/state-panels";
import { createIdempotencyKey } from "@/lib/idempotency";
import { COMMON_TIMEZONES } from "@/lib/timezones";

const createProjectSchema = z.object({
  name: z.string().trim().min(1, "Project name is required"),
  timezone: z.string().min(1, "Timezone is required"),
});

type CreateProjectFormValues = z.infer<typeof createProjectSchema>;

export function CreateProjectDialog({
  onCreated,
}: {
  onCreated: (project: Project) => void;
}) {
  const [open, setOpen] = useState(false);
  const [submitError, setSubmitError] = useState<unknown>(null);
  const keyRef = useRef<string | null>(null);

  const {
    register,
    control,
    handleSubmit,
    reset,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<CreateProjectFormValues>({
    resolver: zodResolver(createProjectSchema),
    defaultValues: {
      name: "",
      timezone: "Asia/Kolkata",
    },
  });

  const handleOpenChange = (next: boolean) => {
    setOpen(next);
    if (!next) {
      setSubmitError(null);
      keyRef.current = null;
      reset({ name: "", timezone: "Asia/Kolkata" });
    }
  };

  const onSubmit = async (values: CreateProjectFormValues) => {
    setSubmitError(null);
    if (!keyRef.current) {
      keyRef.current = createIdempotencyKey("create-project");
    }
    try {
      const created = await getAmberApi().createProject({
        body: values,
        idempotencyKey: keyRef.current,
      });
      keyRef.current = null;
      setOpen(false);
      onCreated(created);
    } catch (err) {
      if (err instanceof AmberError) {
        for (const fe of err.field_errors) {
          if (fe.path === "name" || fe.path === "timezone") {
            setError(fe.path, { message: fe.message });
          }
        }
      }
      setSubmitError(err);
    }
  };

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogTrigger asChild>
        <Button type="button" variant="primary">
          <FolderPlus className="h-4 w-4" aria-hidden="true" />
          Create project
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Create project</DialogTitle>
          <DialogDescription>
            Creates a private draft project in the chosen timezone. Upload your
            purchase order and schedule next.
          </DialogDescription>
        </DialogHeader>

        <div className="mt-4 space-y-4">
          {submitError !== null && (
            <ErrorBanner
              error={submitError}
              onRetry={() => void handleSubmit(onSubmit)()}
            />
          )}

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <div className="space-y-1.5">
              <Label htmlFor="project-name">Project name</Label>
              <Input
                id="project-name"
                placeholder="e.g. Project Beta"
                {...register("name")}
                aria-invalid={Boolean(errors.name)}
              />
              {errors.name && (
                <p className="text-xs text-danger">{errors.name.message}</p>
              )}
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="project-timezone">Project timezone (IANA)</Label>
              <Controller
                name="timezone"
                control={control}
                render={({ field }) => (
                  <Select value={field.value} onValueChange={field.onChange}>
                    <SelectTrigger id="project-timezone">
                      <SelectValue placeholder="Select timezone" />
                    </SelectTrigger>
                    <SelectContent>
                      {COMMON_TIMEZONES.map((tz) => (
                        <SelectItem key={tz} value={tz}>
                          {tz}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                )}
              />
              {errors.timezone && (
                <p className="text-xs text-danger">{errors.timezone.message}</p>
              )}
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <Button
                type="button"
                variant="secondary"
                onClick={() => handleOpenChange(false)}
              >
                Cancel
              </Button>
              <Button type="submit" disabled={isSubmitting}>
                {isSubmitting ? "Creating..." : "Create project"}
              </Button>
            </div>
          </form>
        </div>
      </DialogContent>
    </Dialog>
  );
}
