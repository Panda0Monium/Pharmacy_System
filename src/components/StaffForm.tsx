"use client"; // Ensures this component runs on the client-side

import React from "react";
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "./ui/form";
import { Button } from "./ui/button";
import { Input } from "./ui/input";

// Extend the form schema for user details
const formSchema = z.object({
  userName: z.string().min(2, {
    message: "User name must be at least 2 characters.",
  }),
  userType: z.enum(["Admin", "Staff", "Patient"], {
    message: "User type is required.",
  }),
  authentication: z.string().min(6, {
    message: "Authentication information must be at least 6 characters.",
  }),
});

export default function StaffForm() {
  const form = useForm<z.infer<typeof formSchema>>({
    resolver: zodResolver(formSchema),
    defaultValues: {
      userName: "",
      userType: "Admin", // Default value for user type
      authentication: "",
    },
  });

  async function onSubmit(values: z.infer<typeof formSchema>) {
    try {
      const response = await fetch("", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(values),
      });

      if (!response.ok) {
        throw new Error("Network response was not ok");
      }

      const data = await response.json();
      console.log("Pharmacy Staff Member Created:", data);
      // Optionally reset the form or provide feedback to the user
      form.reset();
    } catch (error) {
      console.error("Error submitting form:", error);
    }
  }

  return (
    <div className="container">
      <Form {...form}>
        <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-8">
          {/* User Name */}
          <FormField
            control={form.control}
            name="userName"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Username: </FormLabel>
                <FormControl>
                  <Input placeholder="Enter username:" {...field} />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />

          {/* User Type */}
          <FormField
            control={form.control}
            name="userType"
            render={({ field }) => (
              <FormItem>
                <FormLabel>User Type:</FormLabel>
                <FormControl>
                  <select {...field} className="border p-2 rounded">
                    <option value="Admin">Admin</option>
                    <option value="Staff">Staff</option>
                    <option value="Patient">Patient</option>
                  </select>
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />
          <FormField
            control={form.control}
            name="authentication"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Authentication:</FormLabel>
                <FormControl>
                  <Input placeholder="Enter authentication info" {...field} />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />

          <Button type="submit">Add Staff:</Button>
        </form>
      </Form>
    </div>
  );
}
