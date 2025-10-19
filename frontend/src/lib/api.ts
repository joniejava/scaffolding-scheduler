export async function sendWhatsApp(toMsisdn: string, jobRef?: string) {
  const res = await fetch("http://127.0.0.1:8000/whatsapp/send-job-ref", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ to_msisdn: toMsisdn, job_ref: jobRef ?? null })
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `Failed with ${res.status}`);
  }
  return res.json();
}
