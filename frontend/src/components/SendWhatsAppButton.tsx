import { useState } from "react";
import { sendWhatsApp } from "../lib/api";

export default function SendWhatsAppButton({
  toMsisdn,
  jobRef,
  label = "Send via WhatsApp",
}: { toMsisdn: string; jobRef?: string; label?: string }) {
  const [loading, setLoading] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);

  const onClick = async () => {
    setLoading(true); setMsg(null);
    try {
      await sendWhatsApp(toMsisdn, jobRef);
      setMsg("Sent ✅");
    } catch (e: any) {
      setMsg(`Error: ${e.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: "inline-flex", gap: 8, alignItems: "center" }}>
      <button onClick={onClick} disabled={loading}
        style={{ padding: "6px 10px", borderRadius: 8, border: "1px solid #ddd" }}>
        {loading ? "Sending..." : label}
      </button>
      {msg && <span style={{ fontSize: 12 }}>{msg}</span>}
    </div>
  );
}
