import { QueryClient } from "@tanstack/react-query";
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { setAmberApiForTesting } from "@/api/client";
import { MockAmberApi } from "@/api/mockClient";
import { sessionStore } from "@/api/sessionStore";
import { App, createAppQueryClient } from "@/App";

function createTestClient(): QueryClient {
  return createAppQueryClient();
}

describe("Amber Cue frontend acceptance criteria (§7)", () => {
  beforeEach(() => {
    window.history.pushState({}, "", "/");
    sessionStore.clear();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("1. Loads public landing at phone width with zero API calls, Start now precedes preview and opens sign-in -> Projects", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: 375,
    });

    const api = new MockAmberApi();
    const getSessionSpy = vi.spyOn(api, "getSession");
    setAmberApiForTesting(api);

    render(<App queryClient={createTestClient()} />);

    const h1 = screen.getByRole("heading", {
      level: 1,
      name: /Will it arrive\? Will it be ready to work\?/i,
    });
    const startNowLink = screen.getByRole("link", { name: /Start now/i });
    const samplePreview = screen.getByLabelText(/Sample conversation/i);

    expect(h1).toBeVisible();
    expect(startNowLink).toHaveAttribute("href", "/sign-in");
    expect(samplePreview).toBeVisible();

    // Zero API calls on "/"
    expect(fetchSpy).not.toHaveBeenCalled();
    expect(getSessionSpy).not.toHaveBeenCalled();

    // Headline and Start now appear before Sample conversation in DOM order (and mobile layout)
    expect(
      h1.compareDocumentPosition(samplePreview) &
        Node.DOCUMENT_POSITION_FOLLOWING
    ).toBeTruthy();
    expect(
      startNowLink.compareDocumentPosition(samplePreview) &
        Node.DOCUMENT_POSITION_FOLLOWING
    ).toBeTruthy();

    // Click Start now -> /sign-in -> Sign in -> /projects
    const user = userEvent.setup();
    await user.click(startNowLink);

    expect(
      await screen.findByRole("heading", { name: /Sign in/i })
    ).toBeVisible();

    await user.type(screen.getByLabelText(/Username/i), "kaya");
    await user.type(screen.getByLabelText(/Password/i), "ambercue-pass");
    await user.click(screen.getByRole("button", { name: /^Sign in$/i }));

    expect(
      await screen.findByRole("heading", { name: /^Projects$/i })
    ).toBeVisible();
    expect(await screen.findByText("Project Alpha")).toBeVisible();
  });

  it("2. Switching from Alpha to Beta closes Alpha stream and leaves only Beta evidence, messages, cursor and controls", async () => {
    const api = new MockAmberApi({ preauthenticated: true });
    // Create Beta project so two projects exist
    const beta = await api.createProject({
      body: { name: "Project Beta", timezone: "Asia/Kolkata" },
      idempotencyKey: "beta-init",
    });

    const closedUrls: Array<string> = [];
    const origStream = api.streamEvents.bind(api);
    vi.spyOn(api, "streamEvents").mockImplementation((input) => {
      const es = origStream(input);
      const origClose = es.close.bind(es);
      es.close = () => {
        closedUrls.push(es.url);
        origClose();
      };
      return es;
    });

    setAmberApiForTesting(api);
    window.history.pushState({}, "", "/projects/alpha");
    render(<App queryClient={createTestClient()} />);

    // Confirm Alpha is open with Alpha's finding and Simulated controls
    expect(
      await screen.findByText(/Friday crane lift/i)
    ).toBeVisible();
    expect(screen.getByText(/Simulated demo controls/i)).toBeVisible();
    expect(
      screen.getByText(/Re: CH-01 chiller\. Targeting Friday/i)
    ).toBeVisible();

    // Switch project to Beta via the project selector
    const user = userEvent.setup();
    const selector = screen.getByRole("combobox", { name: /Select project/i });
    await user.click(selector);
    const betaOption = await screen.findByRole("option", {
      name: "Project Beta",
    });
    await user.click(betaOption);

    // Wait for Beta to load
    await waitFor(() => {
      expect(window.location.pathname).toBe(`/projects/${beta.id}`);
    });
    expect(
      await screen.findByText(/Draft project awaiting confirmed documents/i)
    ).toBeVisible();

    // Alpha stream was closed, Alpha messages and Alpha demo controls are gone
    expect(
      closedUrls.some((u) => u.includes("/projects/alpha/events/stream"))
    ).toBe(true);
    expect(
      screen.queryByText(/Re: CH-01 chiller\. Targeting Friday/i)
    ).not.toBeInTheDocument();
    expect(
      screen.queryByText(/Simulated demo controls/i)
    ).not.toBeInTheDocument();
  });

  it("3. Approving the chiller review triggers one review run, one simulated send, and persists after refresh", async () => {
    const api = new MockAmberApi({ preauthenticated: true });
    const resolveSpy = vi.spyOn(api, "resolveReview");
    setAmberApiForTesting(api);

    window.history.pushState({}, "", "/projects/alpha/reviews");
    const qc1 = createTestClient();
    const { unmount } = render(<App queryClient={qc1} />);

    expect(
      await screen.findByText(
        /Will CH-01 arrive before Friday’s lift or leave the factory on Friday\?/i
      )
    ).toBeVisible();

    const user = userEvent.setup();
    const approveBtn = screen.getByRole("button", { name: /^Approve$/i });
    await user.click(approveBtn);

    await waitFor(() => {
      expect(resolveSpy).toHaveBeenCalledTimes(1);
    });
    expect(
      await screen.findByText(/Sent follow-up \(Simulated\)/i)
    ).toBeVisible();

    // Simulate page refresh (new QueryClient, memory CSRF cleared, restored via getSession)
    unmount();
    sessionStore.clear();
    window.history.pushState({}, "", "/projects/alpha/reviews");
    const qc2 = createTestClient();
    render(<App queryClient={qc2} />);

    expect(
      await screen.findByText(/Sent follow-up \(Simulated\)/i)
    ).toBeVisible();
    expect(await screen.findByText(/Follow-up: Sent/i)).toBeVisible();
  });

  it("4. Workspace automation on + Alpha explicitly off shows Off · Project override and inheriting project shows On · App default", async () => {
    const api = new MockAmberApi({ preauthenticated: true });
    const beta = await api.createProject({
      body: { name: "Project Beta", timezone: "Asia/Kolkata" },
      idempotencyKey: "beta-auto-test",
    });
    setAmberApiForTesting(api);

    window.history.pushState({}, "", "/projects/alpha/settings");
    render(<App queryClient={createTestClient()} />);

    const wsSwitch = await screen.findByRole("switch", {
      name: /Auto follow-ups default across workspace/i,
    });
    const user = userEvent.setup();

    // Toggle workspace default ON -> opens confirmation dialog -> Cancel first (sends nothing)
    await user.click(wsSwitch);
    const dialog = await screen.findByRole("alertdialog");
    expect(
      within(dialog).getByText(/Turn on auto follow-ups\?/i)
    ).toBeVisible();
    expect(
      within(dialog).getByText(
        /Applies to projects following the app default\./i
      )
    ).toBeVisible();

    await user.click(within(dialog).getByRole("button", { name: /^Cancel$/i }));
    expect(wsSwitch).toHaveAttribute("data-state", "unchecked");

    // Toggle ON again and confirm
    await user.click(wsSwitch);
    const dialog2 = await screen.findByRole("alertdialog");
    await user.click(
      within(dialog2).getByRole("button", { name: /^Turn on$/i })
    );

    await waitFor(() => {
      expect(wsSwitch).toHaveAttribute("data-state", "checked");
    });

    // Explicitly turn Alpha off
    const offRadio = screen.getByRole("radio", {
      name: /Off \(Project override\)/i,
    });
    await user.click(offRadio);

    await waitFor(() => {
      expect(
        screen.getAllByText("Off · Project override").length
      ).toBeGreaterThan(0);
    });

    // Navigate to Projects page and verify Beta shows On · App default
    await user.click(screen.getByRole("link", { name: /All projects/i }));
    expect(
      await screen.findByRole("heading", { name: /^Projects$/i })
    ).toBeVisible();
    expect(screen.getByText("Off · Project override")).toBeVisible();
    expect(screen.getByText("On · App default")).toBeVisible();
    expect(beta.id).toBeTruthy();
  });

  it("5. Denied microphone permission keeps typed composer working and submits the same MessageInput", async () => {
    const api = new MockAmberApi({ preauthenticated: true });
    const sendSpy = vi.spyOn(api, "sendMessage");
    setAmberApiForTesting(api);

    // Mock SpeechRecognition that triggers permission denied
    class DeniedSpeechRecognition {
      continuous = false;
      interimResults = false;
      lang = "en-US";
      onresult: ((ev: unknown) => void) | null = null;
      onerror: ((ev: { error: string }) => void) | null = null;
      onend: (() => void) | null = null;
      start() {
        this.onerror?.({ error: "not-allowed" });
        this.onend?.();
      }
      stop() {}
      abort() {}
    }

    Object.defineProperty(window, "SpeechRecognition", {
      writable: true,
      configurable: true,
      value: DeniedSpeechRecognition,
    });

    window.history.pushState({}, "", "/projects/alpha");
    render(<App queryClient={createTestClient()} />);

    const user = userEvent.setup();
    const micButton = await screen.findByRole("button", {
      name: /Dictate question/i,
    });
    await user.click(micButton);

    expect(
      await screen.findByText(/Microphone permission denied/i)
    ).toBeVisible();

    const composer = screen.getByLabelText(/Ask Amber a question/i);
    await user.type(composer, "What is the CH-01 crane cutoff?");
    await user.click(screen.getByRole("button", { name: /^Send$/i }));

    await waitFor(() => {
      expect(sendSpy).toHaveBeenCalledWith({
        project_id: "alpha",
        body: {
          text: "What is the CH-01 crane cutoff?",
          client_message_id: expect.any(String) as string,
        },
      });
    });

    expect(
      await screen.findByText(/What is the CH-01 crane cutoff\?/i)
    ).toBeVisible();
    expect(
      await screen.findByText(
        /CH-01 requires attention for Friday crane lift/i
      )
    ).toBeVisible();
  });

  it("6. Stream disconnect falls back to polling replay and recovers the durable final answer once", async () => {
    const api = new MockAmberApi({ preauthenticated: true });

    // Force EventSource to emit an error (simulating dropped SSE connection)
    vi.spyOn(api, "streamEvents").mockImplementation((input) => {
      const broken = {
        url: `/api/v1/projects/${input.project_id}/events/stream`,
        withCredentials: false,
        readyState: 2,
        CONNECTING: 0,
        OPEN: 1,
        CLOSED: 2,
        onopen: null,
        onmessage: null,
        onerror: null as ((ev: Event) => void) | null,
        addEventListener: vi.fn(),
        removeEventListener: vi.fn(),
        dispatchEvent: vi.fn(() => true),
        close: vi.fn(),
      } as unknown as EventSource;
      setTimeout(() => {
        broken.onerror?.call(broken, new Event("error"));
      }, 15);
      return broken;
    });

    const listEventsSpy = vi.spyOn(api, "listEvents");
    setAmberApiForTesting(api);

    window.history.pushState({}, "", "/projects/alpha");
    render(<App queryClient={createTestClient()} />);

    expect(
      await screen.findByText(/Polling replay/i)
    ).toBeVisible();

    const user = userEvent.setup();
    await user.type(
      screen.getByLabelText(/Ask Amber a question/i),
      "Will CH-01 make Friday lift?"
    );
    await user.click(screen.getByRole("button", { name: /^Send$/i }));

    await waitFor(() => {
      expect(listEventsSpy).toHaveBeenCalled();
    });

    const answers = await screen.findAllByText(
      /CH-01 requires attention for Friday crane lift/i
    );
    expect(answers).toHaveLength(1);
  });
});
