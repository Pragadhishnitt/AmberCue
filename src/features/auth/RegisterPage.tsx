import { zodResolver } from "@hookform/resolvers/zod";
import { UserPlus } from "lucide-react";
import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { Link, useNavigate } from "react-router-dom";
import { z } from "zod";
import { getAmberApi } from "@/api/client";
import { AmberError } from "@/api/errors";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { ErrorBanner } from "@/components/ui/state-panels";
import { AuthShell } from "./AuthShell";
import { useSession } from "./SessionContext";

const registerSchema = z.object({
  username: z.string().min(1, "Username is required").max(64),
  password: z
    .string()
    .min(8, "Password must be 8 to 256 characters")
    .max(256, "Password must be at most 256 characters"),
});

type RegisterFormValues = z.infer<typeof registerSchema>;

export function RegisterPage() {
  const navigate = useNavigate();
  const { session, status, ensureSession } = useSession();
  const [submitError, setSubmitError] = useState<unknown>(null);

  useEffect(() => {
    if (!session && status === "idle") {
      void ensureSession();
    }
  }, [ensureSession, session, status]);

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<RegisterFormValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: { username: "", password: "" },
  });

  const onSubmit = async (values: RegisterFormValues) => {
    setSubmitError(null);
    try {
      await getAmberApi().register({ body: values });
      navigate("/projects");
    } catch (err) {
      if (err instanceof AmberError) {
        for (const fe of err.field_errors) {
          if (fe.path === "username" || fe.path === "password") {
            setError(fe.path, { message: fe.message });
          }
        }
      }
      setSubmitError(err);
    }
  };

  return (
    <AuthShell showContinue={Boolean(session)}>
      <Card className="w-full max-w-md shadow-[0_24px_60px_-15px_rgba(0,0,0,0.65)]">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-xl">
              <UserPlus className="h-5 w-5 text-amber" aria-hidden="true" />
              Create account
            </CardTitle>
            <CardDescription>
              Start a private workspace with auto follow-ups off by default.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {submitError !== null && (
              <ErrorBanner
                error={submitError}
                onRetry={() => void handleSubmit(onSubmit)()}
              />
            )}

            <form
              onSubmit={handleSubmit(onSubmit)}
              noValidate
              className="space-y-4"
            >
              <div className="space-y-1.5">
                <Label htmlFor="reg-username">Username</Label>
                <Input
                  id="reg-username"
                  autoComplete="username"
                  {...register("username")}
                  aria-invalid={Boolean(errors.username)}
                />
                {errors.username && (
                  <p className="text-xs text-danger">
                    {errors.username.message}
                  </p>
                )}
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="reg-password">Password</Label>
                <Input
                  id="reg-password"
                  type="password"
                  autoComplete="new-password"
                  {...register("password")}
                  aria-invalid={Boolean(errors.password)}
                />
                <p className="text-xs text-muted">Minimum 8 characters.</p>
                {errors.password && (
                  <p className="text-xs text-danger">
                    {errors.password.message}
                  </p>
                )}
              </div>

              <Button type="submit" className="w-full" disabled={isSubmitting}>
                {isSubmitting ? "Creating account..." : "Create account"}
              </Button>
            </form>

            <p className="text-sm text-muted text-center pt-1">
              Already have an account?{" "}
              <Link
                to="/sign-in"
                className="font-medium text-amber hover:text-amber-hover"
              >
                Sign in
              </Link>
            </p>
          </CardContent>
        </Card>
    </AuthShell>
  );
}
