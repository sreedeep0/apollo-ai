import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Apollo AI",
  description: "Coordinate specialized AI software delivery agents."
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body className="font-sans antialiased">{children}</body>
    </html>
  );
}
