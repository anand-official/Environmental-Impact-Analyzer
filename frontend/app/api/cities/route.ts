import { NextResponse } from "next/server";

import { getBackendBaseUrl, ProxyError, proxyJson } from "@/lib/backend";


export async function GET() {
  try {
    const payload = await proxyJson(`${getBackendBaseUrl()}/cities`);
    return NextResponse.json(payload);
  } catch (error) {
    return NextResponse.json(
      { detail: error instanceof Error ? error.message : "Failed to load cities." },
      { status: error instanceof ProxyError ? error.status : 502 },
    );
  }
}
