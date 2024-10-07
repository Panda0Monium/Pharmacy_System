import type { Metadata } from "next";

import DashBoardNav from "@/components/DashBoardNav";
import DashBoardMenu from "@/components/DashBoardMenu";

export const metadata: Metadata = {
  title: "Pharmacy Database Management System",
  description: "Created by Ctrl Alt Defeat",
};

export default function DashBoardLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>
        <div className="flex flex-col min-h-screen">
          <DashBoardNav />
          <div className="flex flex-1">
            <aside className="w-64 bg-slate-300 p-4">
              <DashBoardMenu />
            </aside>
            <main className="flex-1 p-4">{children}</main>
          </div>
        </div>
      </body>
    </html>
  );
}
