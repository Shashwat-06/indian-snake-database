import type { Metadata } from "next";
import { getMyths } from "@/lib/data";

export const metadata: Metadata = { title: "Snakebite first aid" };

export default function FirstAidPage() {
  const myths = getMyths();
  return (
    <section className="page">
      <h1>Snakebite first aid</h1>
      <div className="panel safety safety-danger">
        <p className="advice">
          Go to the nearest hospital that has anti-snake venom (ASV) immediately. Call 108 (ambulance) or 112.
        </p>
        <p>Every minute counts. Don&apos;t wait for symptoms, and don&apos;t waste time trying to catch or identify the snake.</p>
      </div>
      <div className="two-col">
        <section className="panel">
          <h2>Do</h2>
          <ul>
            <li>Keep the person calm, lying still, and reassure them.</li>
            <li>Keep the bitten limb still, like a fracture: a loose splint or sling.</li>
            <li>Remove rings, watches, bangles and tight clothing near the bite before swelling starts.</li>
            <li>Get to a hospital with anti-snake venom straight away, keeping the person lying down on the way.</li>
            <li>Tell the doctor when the bite happened and any symptoms. A photo of the snake from a safe distance can help, but isn&apos;t needed.</li>
          </ul>
        </section>
        <section className="panel">
          <h2>Don&apos;t</h2>
          <ul>
            <li>Don&apos;t cut the bite, suck out venom, or burn it.</li>
            <li>Don&apos;t tie a tight tourniquet.</li>
            <li>Don&apos;t apply ice, herbs, chemicals or other remedies.</li>
            <li>Don&apos;t give alcohol or painkillers like aspirin.</li>
            <li>Don&apos;t go to a traditional healer instead of a hospital.</li>
            <li>Don&apos;t try to catch or kill the snake.</li>
          </ul>
        </section>
      </div>
      <p className="small">
        Based on the Ministry of Health &amp; Family Welfare (2016) Standard Treatment Guidelines: Management of
        Snakebite (&quot;Do it R.I.G.H.T.&quot;) and WHO SEARO snakebite guidelines (2016). This page is general advice, not a
        substitute for medical care.
      </p>
      {myths.length > 0 && (
        <section className="panel">
          <h2>Myths and facts</h2>
          <dl className="myths">
            {myths.map((m) => (
              <div key={m.myth}>
                <dt>Myth: {m.myth}</dt>
                <dd>Fact: {m.fact}</dd>
              </div>
            ))}
          </dl>
        </section>
      )}
    </section>
  );
}
