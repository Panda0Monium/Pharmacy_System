// CreateStaffPage.tsx
"use client"; // Ensures this component runs on the client-side

import StaffForm from "@/components/StaffForm";
import React from "react";

export default function CreateStaffPage() {
  return (
    <div className="container">
      <h1 className="text-2xl font-semibold mb-6">Create Staff</h1>
      <StaffForm />
    </div>
  );
}
