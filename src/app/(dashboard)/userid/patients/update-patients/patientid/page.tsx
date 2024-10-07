// UpdatePatientPage.tsx
"use client"; // Ensures this component runs on the client-side

import UpdatePatientForm from "@/components/UpdatePatientForm";
import React, { useEffect, useState } from "react";

export default function UpdatePatientPage({
  patientId,
}: {
  patientId: string;
}) {
  return (
    <div className="container">
      <h1 className="text-2xl font-semibold mb-6">Update Patient</h1>
      <UpdatePatientForm />
    </div>
  );
}
