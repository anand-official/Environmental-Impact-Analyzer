import { NextRequest, NextResponse } from "next/server";

import { getBackendBaseUrl, ProxyError, proxyJson } from "@/lib/backend";


export async function GET(request: NextRequest) {
  const { searchParams } = new URL(request.url);
  const limit = searchParams.get("limit") ?? "10";

  try {
    const payload = await proxyJson(`${getBackendBaseUrl()}/top-polluted?limit=${limit}`);
    return NextResponse.json(payload);
  } catch (error) {
    return NextResponse.json(
      { detail: error instanceof Error ? error.message : "Failed to load top polluted cities." },
      { status: error instanceof ProxyError ? error.status : 502 },
    );
  }
}
