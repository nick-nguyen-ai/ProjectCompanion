import type { Metadata } from "next";
import "./globals.css";
import TopNav from "./components/Layout/TopNav";
import ChatPanel from "./components/Chat/ChatPanel";
import { CopilotProvider } from "./providers";
import "@copilotkit/react-ui/styles.css";

export const metadata: Metadata = {
  title: "AIGMV Notebook - Modern Minimal",
  description: "Agentic Model Validation Platform",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html: `(function(){try{if(localStorage.getItem('ui2_layout')!=='top'){document.documentElement.classList.add('sidebar-mode')}}catch(e){}})()`,
          }}
        />
      </head>
      <body>
        <CopilotProvider>
          <div className="app-wrapper">
            <TopNav />
            <div className="main-container">
              {children}
            </div>
            <ChatPanel />
          </div>
        </CopilotProvider>
      </body>
    </html>
  );
}
