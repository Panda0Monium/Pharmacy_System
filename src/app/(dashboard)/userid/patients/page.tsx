"use client";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";
import { Plus, Trash } from "lucide-react";
import Link from "next/link";
import React, { useState, useEffect } from "react";

export default function PatientsPage() {
  const [patients, setPatients] = useState([]);
  useEffect(() => {
    async function fetchPatients() {
      const response = await fetch("/api/patients");
      const data = await response.json();
      setPatients(data);
    }

    fetchPatients();
  }, []);

  return (
    <div className="min-h-screen p-6">
      <div className="flex justify-between">
        <h1 className="text-2xl font-semibold mb-8">Patients List</h1>
        <div className="mt-3 mx-3 gap-3">
          <Button variant="outline">
            <Link href="/userid/patients/create-patients">
              <Plus />
            </Link>
          </Button>
          <Button variant="outline">
            <Link href="/userid/patients/update-patients/patientid">
              Update Patient
            </Link>
          </Button>

          <AlertDialog>
            <AlertDialogTrigger asChild>
              <Button className="p-0">
                <Trash />
              </Button>
            </AlertDialogTrigger>
            <AlertDialogContent>
              <AlertDialogHeader>
                <AlertDialogTitle>Are you absolutely sure?</AlertDialogTitle>
                <AlertDialogDescription>
                  Are you sure that you want to delete [Patient Name]?
                </AlertDialogDescription>
              </AlertDialogHeader>
              <AlertDialogFooter>
                <AlertDialogCancel>Cancel</AlertDialogCancel>
                <AlertDialogAction asChild>
                  <Button variant="destructive" className="bg-red-500">
                    Delete
                  </Button>
                </AlertDialogAction>
              </AlertDialogFooter>
            </AlertDialogContent>
          </AlertDialog>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {/* //Need Data for table  */}
        {patients.map((patient) => (
          <div
            key={patient.id}
            className="bg-white rounded-lg shadow-md p-6 hover:bg-gray-100"
          >
            <h2 className="text-lg font-semibold">{patient.name}</h2>
            <p className="mt-2">Age: {patient.age}</p>
            <p className="mt-2">Condition: {patient.condition}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
