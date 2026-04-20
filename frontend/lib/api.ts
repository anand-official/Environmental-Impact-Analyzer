import type { CitiesResponse, ImpactResponse, TopPollutedResponse, TrendResponse } from "@/lib/types";


async function requestJson<T>(path: string): Promise<T> {
  const response = await fetch(path, {
    method: "GET",
    cache: "no-store",
  });

  if (!response.ok) {
    const payload = (await response.json().catch(() => null)) as { detail?: string } | null;
    throw new Error(payload?.detail ?? `Request failed for ${path}`);
  }

  return (await response.json()) as T;
}


export function fetchCities() {
  return requestJson<CitiesResponse>("/api/cities");
}


export function fetchImpact(city: string) {
  return requestJson<ImpactResponse>(`/api/impact/${encodeURIComponent(city)}`);
}


export function fetchTrend(city: string, days = 14) {
  return requestJson<TrendResponse>(`/api/trend/${encodeURIComponent(city)}?days=${days}`);
}


export function fetchTopPolluted(limit = 10) {
  return requestJson<TopPollutedResponse>(`/api/top-polluted?limit=${limit}`);
}

