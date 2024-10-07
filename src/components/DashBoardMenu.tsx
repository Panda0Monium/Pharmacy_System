"use client";
import React, { useState } from "react";
import { Button } from "./ui/button";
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
} from "./ui/alert-dialog";
import Link from "next/link";

export default function DashBoardMenu() {
  const [activeItem, setActiveItem] = useState("Dashboard");

  const handleItemClick = (item: React.SetStateAction<string>) => {
    setActiveItem(item);
  };

  return (
    <div className="bg-slate-300 p-4">
      <Link href="/userid">
        <div
          className={`menu-item cursor-pointer p-2 rounded-lg ${
            activeItem === "Dashboard" ? "bg-gray-400" : "hover:bg-gray-300"
          }`}
          onClick={() => handleItemClick("Dashboard")}
          role="button"
          aria-pressed={activeItem === "Dashboard"}
        >
          Dashboard
        </div>
      </Link>
      <Link href="/userid/patients">
        <div
          className={`menu-item cursor-pointer p-2 rounded-lg ${
            activeItem === "Patients" ? "bg-gray-400" : "hover:bg-gray-300"
          }`}
          onClick={() => handleItemClick("Patients")}
          role="button"
          aria-pressed={activeItem === "Patients"}
        >
          Patients
        </div>
      </Link>
      <Link href="/userid/staff">
        <div
          className={`menu-item cursor-pointer p-2 rounded-lg ${
            activeItem === "Staff" ? "bg-gray-400" : "hover:bg-gray-300"
          }`}
          onClick={() => handleItemClick("Staff")}
          role="button"
          aria-pressed={activeItem === "Staff"}
        >
          Staff
        </div>
      </Link>

      <AlertDialog>
        <AlertDialogTrigger asChild>
          <Button className="p-0">Logout</Button>
        </AlertDialogTrigger>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Are you absolutely sure?</AlertDialogTitle>
            <AlertDialogDescription>
              You will be logged out from the pharmacy database system.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Cancel</AlertDialogCancel>
            <AlertDialogAction asChild>
              <div
                className={`menu-item cursor-pointer p-2 rounded-lg ${
                  activeItem === "Logout" ? "bg-gray-400" : "hover:bg-gray-300"
                }`}
                onClick={() => handleItemClick("Logout")}
                role="button"
                aria-pressed={activeItem === "Logout"}
              >
                Logout
              </div>
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}
