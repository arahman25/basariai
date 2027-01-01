import type { Metadata } from "next";
import { AppProvider } from "@/components/AppContext";
import "./globals.css";

export const metadata: Metadata = {
  title: "Basari AI — Brand-Aware Instagram Content Studio",
  description:
    "Create on-brand Instagram captions and hashtags in English, Modern Standard Arabic, and Egyptian Arabic using your own OpenAI or Gemini API key.",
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
    <html lang="en" dir="ltr">
      <body>
        <AppProvider>{children}</AppProvider>
      </body>
    </html>
  );
}
