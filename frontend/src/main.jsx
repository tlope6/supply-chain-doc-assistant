import { useState } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";
const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

async function call(path, options) {
  const res = await fetch(API + path, options);
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Request failed");
  return data;
}

function App() {
  const [result, setResult] = useState(null);
  const [note, setNote] = useState("");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const run = async (fn) => { setNote("Working..."); try { await fn(); setNote(""); } catch (e) { setNote(e.message); } };

  const upload = (file) => file && run(async () => {
    const body = new FormData(); body.append("file", file);
    setResult(null); setResult(await call("/upload", { method: "POST", body }));
  });
  const send = () => run(async () => {
    await call(`/invoices/${result.id}/alert`, { method: "POST" });
    setResult({ ...result, status: "sent" });
  });
  const ask = () => run(async () => {
    const data = await call("/chat", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }) });
    setAnswer(data.answer);
  });

  return (<main>
    <h1>Receiving check</h1>
    <p>Upload an invoice to compare it with its purchase order.</p>
    <input type="file" accept="image/*" onChange={(e) => upload(e.target.files[0])} />
    <p role="status">{note}</p>
    {result && <>
      <table><thead><tr><th>Field</th><th>Invoice</th><th>Order</th></tr></thead><tbody>
        {["quantity", "unit_price"].map((k) => (
          <tr key={k} className={result.order && result.fields[k] !== result.order[k] ? "bad" : ""}>
            <td>{k.replace("_", " ")}</td><td>{result.fields[k] ?? "unreadable"}</td><td>{result.order?.[k] ?? "none"}</td>
          </tr>))}
      </tbody></table>
      {result.flags.length ? result.flags.map((f) => <p className="bad" key={f}>{f}</p>) : <p>Everything matches.</p>}
      {result.status === "review" && <button onClick={send}>Send to Slack</button>}
      {result.status === "sent" && <p>Sent to Slack.</p>}
    </>}
    <h2>Ask about invoices</h2>
    <input value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Which invoices need review?" />
    <button onClick={ask} disabled={!question}>Ask</button>
    <p>{answer}</p>
  </main>);
}
createRoot(document.getElementById("root")).render(<App />);
