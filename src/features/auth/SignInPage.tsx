import { zodResolver } from "@hookform/resolvers/zod";
import { ArrowRight, KeyRound } from "lucide-react";
import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { Link, useNavigate } from "react-router-dom";
import { z } from "zod";
import { getAmberApi, isMockMode } from "@/api/client";
import { AmberError } from "@/api/errors";
import { BrandWordmark } from "@/components/landing/BrandMark";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { ErrorBanner } from "@/components/ui/state-panels";
import { useSession } from "./SessionContext";

const signInSchema = z.object({
  username: z.string().min(1, "Username is required").max(64),
  password: z.string().min(1, "Password is required").max(256),
});

type SignInFormValues = z.infer<typeof signInSchema>;

export function SignInPage() {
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
  } = useForm<SignInFormValues>({
    resolver: zodResolver(signInSchema),
    defaultValues: {
      username: isMockMode() ? "kaya" : "",
      password: isMockMode() ? "ambercue-demo" : "",
    },
  });

  const onSubmit = async (values: SignInFormValues) => {
    setSubmitError(null);
    try {
      await getAmberApi().login({ body: values });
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
    <div className="min-h-screen flex flex-col bg-ivory text-charcoal">
      <header className="border-b border-border bg-ivory">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3.5 sm:px-6">
          <Link to="/" className="inline-flex items-center rounded-control">
            <BrandWordmark />
          </Link>
          {session && (
            <Link
              to="/projects"
              className="inline-flex items-center gap-1.5 rounded-control border border-border bg-surface px-3 py-1.5 text-sm font-medium text-charcoal hover:bg-surface-subtle"
            >
              Continue to Projects
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
            </Link>
          )}
        </div>
      </header>

      <main className="flex flex-1 items-center justify-center px-4 py-12">
        <Card className="w-full max-w-md">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-xl">
              <KeyRound className="h-5 w-5 text-amber" aria-hidden="true" />
              Sign in
            </CardTitle>
            <CardDescription>
              Access your procurement projects and open reviews.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {session && (
              <div className="rounded-control border border-amber-border bg-amber-tint p-3 text-sm flex items-center justify-between gap-2">
                <span>
                  Signed in as{" "}
                  <strong className="font-medium">{session.username}</strong>.
                </span>
                <Link
                  to="/projects"
                  className="font-medium text-amber hover:text-amber-hover whitespace-nowrap"
                >
                  Continue to Projects
                </Link>
              </div>
            )}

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
                <Label htmlFor="signin-username">Username</Label>
                <Input
                  id="signin-username"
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
                <Label htmlFor="signin-password">Password</Label>
                <Input
                  id="signin-password"
                  type="password"
                  autoComplete="current-password"
                  {...register("password")}
                  aria-invalid={Boolean(errors.password)}
                />
                {errors.password && (
                  <p className="text-xs text-danger">
                    {errors.password.message}
                  </p>
                )}
              </div>

              <Button type="submit" className="w-full" disabled={isSubmitting}>
                {isSubmitting ? "Signing in..." : "Sign in"}
              </Button>
            </form>

            {isMockMode() && (
              <p className="text-xs text-muted border-t border-border pt-3">
                Mock mode active: any username and password starts a local
                workspace with Project Alpha.
              </p>
            )}

            <p className="text-sm text-muted text-center pt-1">
              New workspace?{" "}
              <Link
                to="/register"
                className="font-medium text-amber hover:text-amber-hover"
              >
                Create an account
              </Link>
            </p>
          </CardContent>
        </Card>
      </main>
    </div>
  );
}
