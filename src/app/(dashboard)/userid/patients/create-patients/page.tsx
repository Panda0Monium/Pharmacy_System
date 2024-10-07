import PatientForm from "@/components/PatientForm";
import React from "react";

export default function CreatePatientsPage() {
  return (
    <div>
      <h1 className="text-2xl font-semibold mb-6">Add New Patient</h1>
      <PatientForm />
    </div>
  );
}
