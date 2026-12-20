import "./globals.css";
export const metadata = { title: "Email Campaign Platform", description: "Campaign administration" };
export default function RootLayout({children}:{children:React.ReactNode}) {
  return <html lang="en"><body>{children}</body></html>;
}
