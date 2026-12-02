import type { Session } from "./types";

/**
 * Holds authenticated session metadata and CSRF token strictly in memory.
 * Never persists csrf_token to localStorage or sessionStorage.
 */
class InMemorySessionStore {
  private session: Session | null = null;
  private listeners = new Set<() => void>();

  get(): Session | null {
    return this.session;
  }

  getCsrfToken(): string | null {
    return this.session?.csrf_token ?? null;
  }

  set(session: Session | null): void {
    this.session = session;
    for (const listener of this.listeners) {
      listener();
    }
  }

  clear(): void {
    this.set(null);
  }

  subscribe(listener: () => void): () => void {
    this.listeners.add(listener);
    return () => {
      this.listeners.delete(listener);
    };
  }
}

export const sessionStore = new InMemorySessionStore();
