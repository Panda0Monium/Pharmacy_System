import React from "react";
import { Button } from "./ui/button";

export default function HomeNavBar() {
  return (
    <div className="bg-white shadow-md p-4">
      <div className="container mx-auto flex justify-between items-center">
        <div className="text-xl font-bold text-gray-800">Pharmacy System</div>
        <div>
          <Button className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition duration-300">
            Log in
          </Button>
        </div>
      </div>
    </div>
  );
}
