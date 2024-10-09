import React from "react";

export async function getServerSideProps() {
  const res = await fetch("http://localhost:8000/admin/");
  const data = await res.json();

  return { props: { data } };
}

export default function AdminPage() {
  return <div>TEST</div>;
}
