"use client";

import React, { useEffect, useState } from "react";

const DashboardPage = () => {
  const [data, setData] = useState(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const res = await fetch("http://127.0.0.1:8000/dashboard/");
        console.log("Response:", res);
        if (!res.ok)
          throw new Error(`Network response was not ok: ${res.statusText}`);
        const json = await res.json();
        console.log("JSON data:", json);
        setData(json);
      } catch (error) {
        setError(
          error instanceof Error ? error.message : "An unknown error occurred"
        );
      }
    };

    fetchData();
  }, []);

  if (error) return <div>Error: {error}</div>;

  return (
    <div>
      <h1>Dashboard</h1>
      {data ? <pre>{JSON.stringify(data, null, 2)}</pre> : <p>Loading...</p>}
    </div>
  );
};

export default DashboardPage;
