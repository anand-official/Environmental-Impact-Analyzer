export class ProxyError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ProxyError";
    this.status = status;
  }
}


export function getBackendBaseUrl() {
  return process.env.BACKEND_API_URL ?? "http://localhost:8000";
}


export async function proxyJson(url: string) {
  const response = await fetch(url, {
    method: "GET",
    headers: {
      Accept: "application/json",
    },
    cache: "no-store",
  });

  if (!response.ok) {
    const payload = (await response.json().catch(() => null)) as { detail?: string } | null;
    throw new ProxyError(payload?.detail ?? `Backend request failed with status ${response.status}`, response.status);
  }

  return response.json();
}
