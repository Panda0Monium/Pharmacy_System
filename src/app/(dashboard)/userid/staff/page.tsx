"use client";
import { Button } from "@/components/ui/button";
import { Plus } from "lucide-react";
import Link from "next/link";
import React, { useState, useEffect } from "react";

export default function StaffPage() {
  const [staffs, setStaffs] = useState([]);
  useEffect(() => {
    async function fetchPatients() {
      const response = await fetch("/api/staff");
      const data = await response.json();
      setStaffs(data);
    }

    fetchPatients();
  }, []);

  return (
    <div className="min-h-screen p-6">
      <div className="flex justify-between">
        <h1 className="text-2xl font-semibold mb-8">Staff List</h1>
        <Button variant="outline">
          <Link href="/userid/staff/create-staff">
            <Plus />
          </Link>
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {/* //Need Data for table  */}
        {staffs.map((staff) => (
          <div
            key={staff.id}
            className="bg-white rounded-lg shadow-md p-6 hover:bg-gray-100"
          >
            <h2 className="text-lg font-semibold">{staff.name}</h2>
            <p className="mt-2">Username: {staff.username}</p>
            <p className="mt-2">User Type: {staff.usertype}</p>
            <p className="mt-2">Authenication: {staff.authentication}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
