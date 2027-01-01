import type { Metadata } from "next";
import "./globals.css";
import { AuthProvider } from "@/components/auth-provider";

export const metadata: Metadata = {
  title: "EPMS-BMC — Electronics & Phone Shop POS",
  description: "Enterprise Retail POS, Serialized Device Inventory, Warranty & Repair Desk Platform",
};

const PREPAINT_SCRIPT = `
(function() {
  try {
    var t = localStorage.getItem('epms_theme');
    if (t === 'dark' || (!t && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
      document.documentElement.classList.add('dark');
    }
    var a = localStorage.getItem('epms_accent');
    if (a) document.documentElement.setAttribute('data-accent', a);
    var f = localStorage.getItem('epms_font_size') || 'md';
    document.documentElement.setAttribute('data-font-size', f);
  } catch (e) {}
})();
`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: PREPAINT_SCRIPT }} />
      </head>
      <body className="min-h-screen bg-bg text-fg antialiased">
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
