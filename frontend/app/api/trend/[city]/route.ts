import { NextRequest, NextResponse } from "next/server";

import { getBackendBaseUrl, ProxyError, proxyJson } from "@/lib/backend";


export async function GET(
  request: NextRequest,
  { params }: { params: Promise<{ city: string }> },
) {
  const { searchParams } = new URL(request.url);
  const days = searchParams.get("days") ?? "14";

  try {
    const { city } = await params;
    const payload = await proxyJson(
      `${getBackendBaseUrl()}/trend/${encodeURIComponent(city)}?days=${days}`,
    );
    return NextResponse.json(payload);
  } catch (error) {
    return NextResponse.json(
      { detail: error instanceof Error ? error.message : "Failed to load trend data." },
      { status: error instanceof ProxyError ? error.status : 502 },
    );
  }
}
