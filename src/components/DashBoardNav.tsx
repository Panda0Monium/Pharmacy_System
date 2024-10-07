import React from "react";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";

export default function DashBoardNav() {
  return (
    <div>
      <div className="bg-white shadow-md p-4">
        <div className="container mx-auto flex justify-between items-center">
          <div>
            <div>
              <Avatar>
                <AvatarImage src="https://picsum.photos/200/300" />
                <AvatarFallback>CN</AvatarFallback>
              </Avatar>
              <div>John Smith</div>
            </div>
          </div>
          <div className="text-xl font-bold text-gray-800">Pharmacy System</div>
        </div>
      </div>
    </div>
  );
}
