import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: {default: "Daily Brew", template: "%s | Daily Brew"},
  description: "Daily Brew product catalogue demo.",
};

export default function RootLayout({ children }: Readonly<{children: React.ReactNode}>) {
  return <html lang="en-IN"><body>{children}</body></html>;
}
