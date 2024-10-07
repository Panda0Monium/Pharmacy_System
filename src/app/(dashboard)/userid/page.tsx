import Link from "next/link";
import React from "react";

export default function DashBoardPage() {
  return (
    <div className="flex flex-col min-h-screen">
      <main className="flex-1 p-6">
        {/* Welcome message */}
        <h1 className="text-2xl font-semibold mb-10 mx-10">
          Welcome Back, John!
        </h1>

        {/* Grid with dashboard sections */}
        <div className="mx-10">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 justify-center">
            <Link href="/userid/patients">
              <div className="bg-white rounded-lg shadow-md p-6 hover:bg-gray-100 cursor-pointer text-center">
                Patients
              </div>
            </Link>
            <Link href="/userid/staff">
              <div className="bg-white rounded-lg shadow-md p-6 hover:bg-gray-100 cursor-pointer text-center">
                Staff
              </div>
            </Link>
            {/* <div className="bg-white rounded-lg shadow-md p-6 hover:bg-gray-100 cursor-pointer text-center">
              Reports
            </div> */}
          </div>
        </div>
      </main>
    </div>
  );
}
