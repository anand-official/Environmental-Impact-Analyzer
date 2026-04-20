import { NextRequest, NextResponse } from "next/server";

import { getBackendBaseUrl, ProxyError, proxyJson } from "@/lib/backend";


export async function GET(
  _request: NextRequest,
  { params }: { params: Promise<{ city: string }> },
) {
  try {
    const { city } = await params;
    const payload = await proxyJson(`${getBackendBaseUrl()}/impact/${encodeURIComponent(city)}`);
    return NextResponse.json(payload);
  } catch (error) {
    return NextResponse.json(
      { detail: error instanceof Error ? error.message : "Failed to load impact data." },
      { status: error instanceof ProxyError ? error.status : 502 },
    );
  }
}
