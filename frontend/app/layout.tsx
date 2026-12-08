import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import { ReactQueryProvider } from "@/providers/react-query-provider";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "MediAgent | AI Clinical Triage & Decision Support",
  description: "Multi-agent AI clinical triage platform combining verified RAG guidelines and live OpenFDA safety audits to bridge the gap between symptoms and safe, verifiable medical action.",
  applicationName: "MediAgent",
  keywords: [
    "clinical triage",
    "AI medical assistant",
    "clinical decision support",
    "medical AI",
    "multi-agent AI",
    "NICE guidelines",
    "NHS guidelines",
    "OpenFDA",
    "drug safety",
    "symptom checker",
    "medical diagnosis support"
  ],
  authors: [{ name: "MediAgent Team" }],
  creator: "MediAgent Team",
  publisher: "MediAgent",
  formatDetection: {
    telephone: false,
  },
  metadataBase: new URL(process.env.NEXT_PUBLIC_APP_URL || 'http://localhost:3000'),
  openGraph: {
    type: "website",
    locale: "en_US",
    siteName: "MediAgent",
    title: "MediAgent | AI Clinical Triage & Decision Support",
    description: "Multi-agent AI clinical triage platform combining verified RAG guidelines and live OpenFDA safety audits.",
  },
  twitter: {
    card: "summary_large_image",
    title: "MediAgent | AI Clinical Triage & Decision Support",
    description: "Multi-agent AI clinical triage platform combining verified RAG guidelines and live OpenFDA safety audits.",
  },
  robots: {
    index: true,
    follow: true,
  },
  icons: {
    icon: [
      { url: '/icon.svg', type: 'image/svg+xml' },
    ],
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col">
        <ReactQueryProvider>{children}</ReactQueryProvider>
      </body>
    </html>
  );
}
