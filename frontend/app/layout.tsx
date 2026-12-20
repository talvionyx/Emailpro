import './globals.css';
import type { Metadata } from 'next';
export const metadata: Metadata = { title: 'EmailPro | Campaign workspace', description: 'Email campaign management dashboard' };
export default function RootLayout({ children }: { children: React.ReactNode }) { return <html lang="en"><body>{children}</body></html>; }
