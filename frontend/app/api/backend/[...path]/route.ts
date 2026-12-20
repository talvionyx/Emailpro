import { NextRequest, NextResponse } from 'next/server';

async function proxy(req: NextRequest, context: { params: { path: string[] } }) {
  const base = process.env.API_BASE_URL || 'http://127.0.0.1:8000';
  const token = process.env.ADMIN_TOKEN || '';
  const path = (context.params.path || []).map(encodeURIComponent).join('/');
  const url = `${base.replace(/\/$/, '')}/api/${path}${req.nextUrl.search}`;
  const headers = new Headers();
  const contentType = req.headers.get('content-type');
  if (contentType) headers.set('content-type', contentType);
  if (token) headers.set('Authorization', `Bearer ${token}`);
  try {
    const body = ['GET', 'HEAD'].includes(req.method) ? undefined : await req.arrayBuffer();
    const upstream = await fetch(url, { method: req.method, headers, body, cache: 'no-store' });
    const data = await upstream.arrayBuffer();
    return new NextResponse(data, { status: upstream.status, headers: { 'content-type': upstream.headers.get('content-type') || 'application/json' } });
  } catch (error) {
    return NextResponse.json({ error: 'Could not reach the Flask API. Check that the backend is running and API_BASE_URL is correct.' }, { status: 502 });
  }
}
export const GET = proxy;
export const POST = proxy;
export const PUT = proxy;
export const DELETE = proxy;
