import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Basari AI",
  description: "Basari AI repository and development foundation.",
  icons: {
    icon: "/favicon.svg",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
