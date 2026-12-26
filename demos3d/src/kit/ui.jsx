import {useEffect, useState, useCallback} from 'react';
import {createRoot} from 'react-dom/client';

// Small credit pill on every demo: says honestly that this is a showcase model, and leads back to the gallery.
export const ElyaTag = () => (
  <a className="elya-tag" href="/work.html" aria-label="نموذج عرض من Élya، الأسماء والأسعار خيالية. رجوع لمعرض الأعمال"><i />نموذج عرض من Élya · الأسماء والأسعار خيالية</a>
);

// Demo actions never pretend to send anything.
let push = null;
export const toast = (msg) => push?.(msg);
export function Toasts() {
  const [list, setList] = useState([]);
  push = useCallback((msg) => { const id = Math.random(); setList((l) => [...l, {id, msg}]); setTimeout(() => setList((l) => l.filter((x) => x.id !== id)), 3200); }, []);
  return <div className="toasts" role="status" aria-live="polite">{list.map((t) => <div key={t.id} className="toast">{t.msg}</div>)}</div>;
}
export const demoSend = (what = 'الطلب') => toast(`هذا نموذج عرض، ${what} ما انرسل لأي مكان.`);

export const mount = (App) => createRoot(document.getElementById('root')).render(<App />);
export const ar = (n) => Number(n).toLocaleString('ar-SA');
export const useNow = () => { const [, f] = useState(0); useEffect(() => { const i = setInterval(() => f((x) => x + 1), 1000); return () => clearInterval(i); }, []); };
