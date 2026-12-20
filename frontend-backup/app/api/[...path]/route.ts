import { NextRequest, NextResponse } from "next/server";
async function proxy(req: NextRequest, context: {params:{path:string[]}}) {
  const base = process.env.API_BASE_URL || "http://127.0.0.1:8000";
  const token = process.env.ADMIN_TOKEN || "";
  const target = `${base}/api/${context.params.path.join("/")}${req.nextUrl.search}`;
  const headers = new Headers(req.headers);
  headers.delete("host"); headers.set("Authorization", `Bearer ${token}`);
  const body = ["GET","HEAD"].includes(req.method) ? undefined : await req.arrayBuffer();
  const upstream = await fetch(target,{method:req.method,headers,body,cache:"no-store"});
  return new NextResponse(upstream.body,{status:upstream.status,headers:{"content-type":upstream.headers.get("content-type") || "application/json"}});
}
export const GET=proxy; export const POST=proxy; export const PUT=proxy; export const DELETE=proxy;
