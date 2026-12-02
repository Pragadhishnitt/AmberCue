import { FetchAmberApi } from "./fetchClient";
import { MockAmberApi } from "./mockClient";
import type { AmberApi } from "./types";

const useMocks =
  (import.meta.env.VITE_USE_MOCKS as string | undefined) === "true";

let activeApi: AmberApi = useMocks ? new MockAmberApi() : new FetchAmberApi();

export function getAmberApi(): AmberApi {
  return activeApi;
}

export function setAmberApiForTesting(api: AmberApi): void {
  activeApi = api;
}

export function isMockMode(): boolean {
  return activeApi instanceof MockAmberApi;
}
