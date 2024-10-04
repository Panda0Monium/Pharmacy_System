import HomeNavBar from "@/components/HomeNavBar";
import Image from "next/image";

export default function Home() {
  return (
    <div className=" bg-gray-100">
      <HomeNavBar />
      <div>
        <div className="container mx-auto">
          <div className="grid grid-cols-2 h-screen">
            <div className="flex flex-col justify-center">
              <div className="p-4">
                <h1 className=" text-4xl font-bold text-gray-800">
                  Welcome to the Pharmacy System
                </h1>
                <h2 className="text-lg mt-4">
                  Our Pharmacy Management System is your complete solution for
                  streamlining pharmacy operations. Whether you&apos;re managing
                  prescriptions, keeping track of inventory, or ensuring patient
                  safety, our system is built to simplify and automate your
                  daily tasks.
                </h2>
              </div>
            </div>

            <div className="w-full h-full relative ">
              <Image
                src="/images/vertical-pharmacy-image.jpg"
                alt="Pharmacy Image"
                layout="fill"
                objectFit="cover"
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
